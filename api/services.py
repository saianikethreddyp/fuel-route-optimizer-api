"""
Core services for route calculation and fuel optimization.
"""
import math
from decimal import Decimal
from typing import List, Dict, Tuple, Optional
import requests
from django.conf import settings
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

from .models import FuelStation


class GeocodingService:
    """Service for geocoding addresses to coordinates."""
    
    def __init__(self):
        self.geolocator = Nominatim(user_agent="fuel_route_optimizer")
    
    def geocode(self, location: str) -> Optional[Tuple[float, float]]:
        """
        Convert a location string to coordinates.
        
        Args:
            location: Address or city, state string
            
        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        try:
            # Add USA to help with geocoding
            if 'usa' not in location.lower() and 'united states' not in location.lower():
                location = f"{location}, USA"
            
            result = self.geolocator.geocode(location, timeout=10)
            if result:
                return (result.latitude, result.longitude)
            return None
        except Exception as e:
            print(f"Geocoding error for {location}: {e}")
            return None


class RouteService:
    """Service for calculating routes - uses OSRM or fallback to direct calculation."""
    
    # Free and open API
    BASE_URL = "https://router.project-osrm.org/route/v1/driving"
    
    def get_route(self, start_coords: Tuple[float, float], 
                  end_coords: Tuple[float, float]) -> Optional[Dict]:
        """
        Get route between two coordinates.
        Tries OSRM first, falls back to direct line calculation.
        
        Args:
            start_coords: (latitude, longitude) of start
            end_coords: (latitude, longitude) of end
            
        Returns:
            Route information dict or None
        """
        # Try OSRM API first
        route = self._try_osrm(start_coords, end_coords)
        if route:
            return route
        
        # Fallback to direct calculation
        return self._calculate_direct_route(start_coords, end_coords)
    
    def _try_osrm(self, start_coords: Tuple[float, float], 
                  end_coords: Tuple[float, float]) -> Optional[Dict]:
        """Try to get route from OSRM API."""
        try:
            # OSRM expects longitude,latitude format
            coords = f"{start_coords[1]},{start_coords[0]};{end_coords[1]},{end_coords[0]}"
            url = f"{self.BASE_URL}/{coords}"
            
            params = {
                "overview": "full",
                "geometries": "geojson",
                "steps": "false"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("code") == "Ok" and data.get("routes"):
                route = data["routes"][0]
                distance_miles = route["distance"] / 1609.34
                duration_hours = route["duration"] / 3600
                geometry = route["geometry"]["coordinates"]
                
                return {
                    "distance_miles": round(distance_miles, 2),
                    "duration_hours": round(duration_hours, 2),
                    "geometry": geometry
                }
        except Exception as e:
            print(f"OSRM API error (using fallback): {e}")
        return None
    
    def _calculate_direct_route(self, start_coords: Tuple[float, float], 
                                 end_coords: Tuple[float, float]) -> Dict:
        """
        Calculate a direct route between two points.
        Creates intermediate points along the great circle path.
        """
        # Calculate distance using geodesic
        distance_miles = geodesic(start_coords, end_coords).miles
        
        # Estimate driving distance (roads are ~1.3x longer than direct)
        driving_distance = distance_miles * 1.3
        
        # Estimate duration at 60 mph average
        duration_hours = driving_distance / 60
        
        # Generate intermediate points along the route
        num_points = max(10, int(driving_distance / 20))  # Point every ~20 miles
        geometry = self._generate_route_points(start_coords, end_coords, num_points)
        
        return {
            "distance_miles": round(driving_distance, 2),
            "duration_hours": round(duration_hours, 2),
            "geometry": geometry
        }
    
    def _generate_route_points(self, start: Tuple[float, float], 
                                end: Tuple[float, float], 
                                num_points: int) -> List[List[float]]:
        """Generate intermediate points between start and end."""
        points = []
        
        for i in range(num_points + 1):
            fraction = i / num_points
            lat = start[0] + fraction * (end[0] - start[0])
            lng = start[1] + fraction * (end[1] - start[1])
            points.append([lng, lat])  # GeoJSON format: [lng, lat]
        
        return points


class FuelOptimizer:
    """Service for finding optimal fuel stops along a route."""
    
    # Vehicle specifications
    MAX_RANGE_MILES = 500
    FUEL_EFFICIENCY_MPG = 10
    TANK_CAPACITY_GALLONS = MAX_RANGE_MILES / FUEL_EFFICIENCY_MPG  # 50 gallons
    
    # Search parameters
    CORRIDOR_MILES = 15  # Search within 15 miles of route
    RESERVE_MILES = 50   # Keep 50 miles reserve before needing fuel
    
    def __init__(self):
        self.geocoder = GeocodingService()
    
    def find_optimal_stops(self, route_geometry: List[List[float]], 
                           total_distance_miles: float) -> List[Dict]:
        """
        Find optimal fuel stops along a route.
        
        Uses a greedy algorithm to select the cheapest fuel stations
        within range when fuel is needed.
        
        Args:
            route_geometry: List of [lng, lat] coordinates along the route
            total_distance_miles: Total route distance in miles
            
        Returns:
            List of fuel stop dictionaries
        """
        fuel_stops = []
        current_range = self.MAX_RANGE_MILES  # Start with full tank
        distance_traveled = 0
        last_stop_distance = 0
        
        # Get all stations with coordinates
        all_stations = FuelStation.objects.exclude(
            latitude__isnull=True
        ).exclude(
            longitude__isnull=True
        ).order_by('retail_price')
        
        # Sample route points for efficiency (every ~10 miles worth)
        sample_interval = max(1, len(route_geometry) // int(total_distance_miles / 10))
        sampled_points = route_geometry[::sample_interval]
        
        # Calculate distance per segment
        miles_per_segment = total_distance_miles / len(sampled_points) if sampled_points else 0
        
        for i, point in enumerate(sampled_points):
            segment_distance = miles_per_segment
            distance_traveled += segment_distance
            current_range -= segment_distance
            
            # Check if we need fuel (reserve threshold)
            remaining_to_destination = total_distance_miles - distance_traveled
            
            if current_range < self.RESERVE_MILES and remaining_to_destination > self.RESERVE_MILES:
                # Need to find a fuel station
                station = self._find_cheapest_station_near_point(
                    point, all_stations, self.CORRIDOR_MILES
                )
                
                if station:
                    # Calculate how much fuel we need
                    gallons_needed = (self.MAX_RANGE_MILES - current_range) / self.FUEL_EFFICIENCY_MPG
                    cost = float(station.retail_price) * gallons_needed
                    
                    fuel_stops.append({
                        "name": station.name,
                        "address": station.address,
                        "city": station.city,
                        "state": station.state,
                        "price_per_gallon": round(float(station.retail_price), 2),
                        "gallons_needed": round(gallons_needed, 2),
                        "cost": round(cost, 2),
                        "coordinates": [station.longitude, station.latitude],
                        "distance_from_start_miles": round(distance_traveled, 2)
                    })
                    
                    # Refuel to full
                    current_range = self.MAX_RANGE_MILES
                    last_stop_distance = distance_traveled
        
        return fuel_stops
    
    def _find_cheapest_station_near_point(self, point: List[float], 
                                          stations, 
                                          max_distance_miles: float) -> Optional[FuelStation]:
        """
        Find the cheapest fuel station near a route point.
        
        Uses bounding box filtering first for MUCH faster performance,
        then calculates geodesic distance only for stations in the box.
        
        Args:
            point: [longitude, latitude] of the route point
            stations: QuerySet of FuelStation objects ordered by price
            max_distance_miles: Maximum distance from point to station
            
        Returns:
            Cheapest FuelStation within range or None
        """
        point_lat, point_lng = point[1], point[0]  # Convert from [lng, lat]
        
        # Approximate degrees per mile (varies by latitude, but good enough)
        # 1 degree latitude ≈ 69 miles, 1 degree longitude ≈ 69 * cos(lat) miles
        lat_delta = max_distance_miles / 69.0
        lng_delta = max_distance_miles / (69.0 * max(0.1, abs(math.cos(math.radians(point_lat)))))
        
        # Filter stations by bounding box FIRST (fast database query)
        nearby_stations = stations.filter(
            latitude__gte=point_lat - lat_delta,
            latitude__lte=point_lat + lat_delta,
            longitude__gte=point_lng - lng_delta,
            longitude__lte=point_lng + lng_delta
        )
        
        # Now check actual geodesic distance for the smaller set
        point_coords = (point_lat, point_lng)
        
        for station in nearby_stations:
            station_coords = (station.latitude, station.longitude)
            distance = geodesic(point_coords, station_coords).miles
            
            if distance <= max_distance_miles:
                return station
        
        # If no station within preferred range, expand search (3x radius)
        expanded_lat_delta = lat_delta * 3
        expanded_lng_delta = lng_delta * 3
        
        expanded_stations = stations.filter(
            latitude__gte=point_lat - expanded_lat_delta,
            latitude__lte=point_lat + expanded_lat_delta,
            longitude__gte=point_lng - expanded_lng_delta,
            longitude__lte=point_lng + expanded_lng_delta
        )
        
        for station in expanded_stations:
            station_coords = (station.latitude, station.longitude)
            distance = geodesic(point_coords, station_coords).miles
            
            if distance <= max_distance_miles * 3:
                return station
        
        return None
    
    def calculate_total_cost(self, fuel_stops: List[Dict]) -> Tuple[Decimal, Decimal]:
        """
        Calculate total fuel cost and gallons for the trip.
        
        Args:
            fuel_stops: List of fuel stop dictionaries
            
        Returns:
            Tuple of (total_cost, total_gallons)
        """
        total_cost = sum(Decimal(str(stop["cost"])) for stop in fuel_stops)
        total_gallons = sum(Decimal(str(stop["gallons_needed"])) for stop in fuel_stops)
        return (round(total_cost, 2), round(total_gallons, 2))


class RouteOptimizationService:
    """Main service orchestrating route optimization."""
    
    def __init__(self):
        self.geocoder = GeocodingService()
        self.route_service = RouteService()
        self.fuel_optimizer = FuelOptimizer()
    
    def optimize_route(self, start_location: str, end_location: str) -> Dict:
        """
        Calculate optimal fuel stops for a route.
        
        Args:
            start_location: Starting point (city, state or address)
            end_location: Destination (city, state or address)
            
        Returns:
            Complete route optimization response
        """
        # Geocode locations
        start_coords = self.geocoder.geocode(start_location)
        if not start_coords:
            raise ValueError(f"Could not geocode start location: {start_location}")
        
        end_coords = self.geocoder.geocode(end_location)
        if not end_coords:
            raise ValueError(f"Could not geocode end location: {end_location}")
        
        # Get route (single API call)
        route = self.route_service.get_route(start_coords, end_coords)
        if not route:
            raise ValueError("Could not calculate route between locations")
        
        # Find optimal fuel stops
        fuel_stops = self.fuel_optimizer.find_optimal_stops(
            route["geometry"],
            route["distance_miles"]
        )
        
        # Calculate totals
        total_cost, total_gallons = self.fuel_optimizer.calculate_total_cost(fuel_stops)
        
        return {
            "route": route,
            "fuel_stops": fuel_stops,
            "total_fuel_cost": total_cost,
            "total_gallons": total_gallons,
            "vehicle_range_miles": FuelOptimizer.MAX_RANGE_MILES,
            "fuel_efficiency_mpg": FuelOptimizer.FUEL_EFFICIENCY_MPG
        }
