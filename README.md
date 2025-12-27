# Fuel Route Optimizer API

A Django REST API that calculates optimal fuel stops for road trips within the USA, minimizing fuel costs based on real fuel price data from over 8,000 fuel stations.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Solution Approach](#solution-approach)
3. [System Architecture](#system-architecture)
4. [Core Components](#core-components)
5. [Algorithm Design](#algorithm-design)
6. [Database Model](#database-model)
7. [API Documentation](#api-documentation)
8. [Installation and Setup](#installation-and-setup)
9. [Testing Guide](#testing-guide)
10. [Performance Considerations](#performance-considerations)

---

## Problem Statement

### The Real-World Scenario

Consider a truck driver who needs to travel from New York City to Los Angeles, a distance of approximately 3,200 miles. The vehicle has a fuel tank that provides a maximum range of 500 miles when full, operating at a fuel efficiency of 10 miles per gallon.

### The Challenge

Fuel prices across the United States vary significantly by location. Some regions may have prices as low as $2.90 per gallon, while others can reach $4.50 or higher. A driver making random fuel stops without considering prices could end up paying significantly more than necessary.

### The Objective

Build an API service that accepts a start location and end location, then returns:
- The optimal route between the two points
- A list of recommended fuel stops that minimize total fuel expenditure
- The total cost and gallons required for the journey

### Constraints

| Parameter | Value | Explanation |
|-----------|-------|-------------|
| Vehicle Range | 500 miles | Maximum distance on a full tank |
| Tank Capacity | 50 gallons | Full tank size |
| Fuel Efficiency | 10 MPG | Miles traveled per gallon |
| Search Corridor | 15 miles | Maximum deviation from route to reach a station |
| Reserve Threshold | 50 miles | Minimum remaining range before refueling |

---

## Solution Approach

### Overview

The solution follows a three-stage pipeline:

**Stage 1: Geocoding**
Convert human-readable addresses (like "New York, NY") into GPS coordinates (latitude and longitude) that can be used for distance calculations.

**Stage 2: Route Calculation**
Determine the driving route between the start and end coordinates, including total distance, estimated duration, and the geometric path (sequence of coordinates along the route).

**Stage 3: Fuel Optimization**
Traverse the route and identify the cheapest fuel stations along the path, ensuring the vehicle never runs out of fuel while minimizing total cost.

### Why This Approach Works

The problem of finding optimal fuel stops can be modeled as a variant of the "gas station problem" in computer science. While finding the globally optimal solution would require examining all possible combinations of stops (exponential complexity), a greedy approach provides a practical solution with good results:

- At each decision point, select the cheapest available option
- Ensure constraints (vehicle range) are always satisfied
- The solution may not be globally optimal but is computationally efficient

---

## System Architecture

### High-Level Design

```
Client (Postman/Frontend)
         |
         v
    [Django REST API]
         |
         v
    [Views Layer] ─── Request validation using Serializers
         |
         v
    [Services Layer]
         |
    ├── GeocodingService ─── Nominatim/OpenStreetMap
    ├── RouteService ─── OSRM API (with fallback)
    └── FuelOptimizer ─── SQLite Database
         |
         v
    [Response] ─── Optimized route with fuel stops
```

### Request Flow

1. Client sends POST request with start and end locations
2. Views layer validates the request using serializers
3. RouteOptimizationService orchestrates the three stages
4. Response is serialized and returned to client

---

## Core Components

### 1. GeocodingService

**Purpose:** Convert text addresses to GPS coordinates

**Implementation:** Uses the Nominatim geocoder from OpenStreetMap via the geopy library

**Key Method:**
```python
def geocode(self, location: str) -> Optional[Tuple[float, float]]:
    # Appends ", USA" to improve geocoding accuracy
    # Returns (latitude, longitude) tuple or None if not found
```

**Why Nominatim:** Free, open-source, and provides good coverage for US locations without API key requirements.

### 2. RouteService

**Purpose:** Calculate driving routes between two coordinate pairs

**Primary Method:** OSRM (Open Source Routing Machine) API
- Provides actual road-following routes
- Returns distance, duration, and geometry

**Fallback Method:** Direct calculation
- Used when OSRM API is unavailable
- Calculates great-circle distance with 1.3x multiplier for road distance
- Generates intermediate points along a straight line

**Why Fallback:** External APIs can fail due to rate limits, network issues, or SSL problems. The fallback ensures the API always returns a result.

### 3. FuelOptimizer

**Purpose:** Find the cheapest fuel stations along a route

**Key Parameters:**
- MAX_RANGE_MILES = 500
- FUEL_EFFICIENCY_MPG = 10
- CORRIDOR_MILES = 15
- RESERVE_MILES = 50

**Core Logic:**
1. Start with a full tank (500 miles range)
2. Traverse route points, consuming fuel proportionally
3. When remaining range drops below 50 miles:
   - Search for stations within 15 miles of current position
   - Select the cheapest station (ordered by price in database)
   - Calculate gallons needed to refill tank
   - Update range to full (500 miles)
4. Continue until destination is reached

### 4. RouteOptimizationService

**Purpose:** Orchestrate all services into a single API call

**Workflow:**
```
geocode(start) → geocode(end) → get_route() → find_optimal_stops() → calculate_totals()
```

---

## Algorithm Design

### The Greedy Fuel Stop Algorithm

The algorithm uses a greedy approach, making locally optimal decisions at each step.

**Pseudocode:**

```
ALGORITHM FindOptimalFuelStops(route, total_distance):
    current_range = MAX_RANGE (500 miles)
    distance_traveled = 0
    fuel_stops = empty list
    
    FOR each segment in route:
        distance_traveled += segment_distance
        current_range -= segment_distance
        remaining_distance = total_distance - distance_traveled
        
        IF current_range < RESERVE_THRESHOLD AND remaining_distance > RESERVE_THRESHOLD:
            station = FindCheapestStationNearPoint(current_position)
            
            IF station found:
                gallons_needed = (MAX_RANGE - current_range) / MPG
                cost = gallons_needed * station.price
                
                ADD station to fuel_stops
                current_range = MAX_RANGE  // Refuel to full
        
    RETURN fuel_stops
```

**Station Search Algorithm:**

```
ALGORITHM FindCheapestStationNearPoint(point, max_distance):
    // Step 1: Bounding box filter (fast database query)
    lat_delta = max_distance / 69.0  // degrees per mile
    lng_delta = max_distance / (69.0 * cos(latitude))
    
    candidate_stations = SELECT * FROM stations WHERE
        latitude BETWEEN (point.lat - lat_delta) AND (point.lat + lat_delta)
        AND longitude BETWEEN (point.lng - lng_delta) AND (point.lng + lng_delta)
        ORDER BY price ASC
    
    // Step 2: Verify actual distance for candidates
    FOR each station in candidate_stations:
        actual_distance = geodesic_distance(point, station)
        IF actual_distance <= max_distance:
            RETURN station  // First match is cheapest due to ordering
    
    RETURN null
```

### Time Complexity Analysis

| Operation | Complexity | Notes |
|-----------|------------|-------|
| Geocoding | O(1) | Single API call per location |
| Route calculation | O(1) | Single API call |
| Station search (original) | O(n) | n = 7,500 stations per point |
| Station search (optimized) | O(k) | k = ~50-100 stations in bounding box |
| Overall algorithm | O(s * k) | s = number of stops needed |

### Why Greedy Works Here

1. **Local optimality leads to good global results:** By always choosing the cheapest available station, we accumulate savings at each stop.

2. **Constraint satisfaction:** The reserve threshold ensures we never run out of fuel, making the greedy choice safe.

3. **Computational efficiency:** Checking all possible combinations would require O(n^s) operations, which is infeasible for long routes.

---

## Database Model

### FuelStation Model

```python
class FuelStation(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2)
    retail_price = models.DecimalField(max_digits=5, decimal_places=2)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
```

### Data Statistics

| Metric | Value |
|--------|-------|
| Total Stations | 8,151 |
| Geocoded Stations | 7,531 (92%) |
| Price Range | $2.50 - $5.00 per gallon |
| Geographic Coverage | Continental United States |

### Data Source

The fuel station data is loaded from a CSV file containing:
- Station names and addresses
- City and state information
- Current retail prices per gallon
- Pre-computed GPS coordinates

---

## API Documentation

### Endpoint 1: Route Optimization

**URL:** `/api/route/`

**Method:** POST

**Content-Type:** application/json

**Request Body:**

```json
{
    "start": "New York, NY",
    "end": "Los Angeles, CA"
}
```

**Request Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| start | string | Yes | Starting location (city, state or full address) |
| end | string | Yes | Destination (city, state or full address) |

**Response Body:**

```json
{
    "route": {
        "distance_miles": 3186.12,
        "duration_hours": 53.1,
        "geometry": [[-74.006, 40.712], ...]
    },
    "fuel_stops": [
        {
            "name": "Certified Oil #400491",
            "address": "I-270 EXIT 52",
            "city": "Columbus",
            "state": "OH",
            "price_per_gallon": 3.20,
            "gallons_needed": 63.72,
            "cost": 204.06,
            "coordinates": [-82.9988, 39.9612],
            "distance_from_start_miles": 637.22
        }
    ],
    "total_fuel_cost": 880.82,
    "total_gallons": 266.83,
    "vehicle_range_miles": 500,
    "fuel_efficiency_mpg": 10
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| route.distance_miles | float | Total driving distance in miles |
| route.duration_hours | float | Estimated driving time in hours |
| route.geometry | array | Array of [longitude, latitude] coordinates |
| fuel_stops | array | List of recommended fuel stop objects |
| fuel_stops[].name | string | Station name |
| fuel_stops[].price_per_gallon | float | Fuel price at this station |
| fuel_stops[].gallons_needed | float | Amount to purchase at this stop |
| fuel_stops[].cost | float | Cost at this stop |
| fuel_stops[].distance_from_start_miles | float | Distance from start to this stop |
| total_fuel_cost | float | Sum of all fuel stop costs |
| total_gallons | float | Total gallons needed for trip |
| vehicle_range_miles | int | Vehicle range assumption (500) |
| fuel_efficiency_mpg | int | Fuel efficiency assumption (10) |

**Error Responses:**

| Status Code | Cause |
|-------------|-------|
| 400 | Missing required fields or invalid location |
| 500 | Internal server error |

---

### Endpoint 2: Health Check

**URL:** `/api/health/`

**Method:** GET

**Response:**

```json
{
    "status": "healthy",
    "total_stations": 8151,
    "geocoded_stations": 7531
}
```

---

## Installation and Setup

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step-by-Step Installation

```bash
# Navigate to project directory
cd fuel_route_api

# Activate virtual environment
source venv/bin/activate    # On macOS/Linux
venv\Scripts\activate       # On Windows

# Install dependencies
pip install -r requirements.txt

# Run database migrations (if needed)
python manage.py migrate

# Start the development server
python manage.py runserver
```

### Verifying Installation

After starting the server, test the health endpoint:

```bash
curl http://127.0.0.1:8000/api/health/
```

Expected response:
```json
{"status": "healthy", "total_stations": 8151, "geocoded_stations": 7531}
```

---

## Testing Guide

### Using cURL

```bash
# Health check
curl http://127.0.0.1:8000/api/health/

# Route optimization
curl -X POST http://127.0.0.1:8000/api/route/ \
  -H "Content-Type: application/json" \
  -d '{"start": "New York, NY", "end": "Los Angeles, CA"}'
```

### Using Postman

**Step 1:** Create a new request

**Step 2:** Configure the request
- Method: POST
- URL: http://127.0.0.1:8000/api/route/

**Step 3:** Set headers
- Key: Content-Type
- Value: application/json

**Step 4:** Set body
- Select "raw"
- Select "JSON" from dropdown
- Enter request body:
```json
{
    "start": "New York, NY",
    "end": "Los Angeles, CA"
}
```

**Step 5:** Send request and verify response

### Sample Test Cases

| Start | End | Approx Distance | Expected Stops |
|-------|-----|-----------------|----------------|
| New York, NY | Los Angeles, CA | 2,800 miles | 5-6 stops |
| Chicago, IL | Nashville, TN | 475 miles | 0-1 stops |
| Seattle, WA | Phoenix, AZ | 1,420 miles | 2-3 stops |
| Boston, MA | Miami, FL | 1,500 miles | 3 stops |
| Houston, TX | Denver, CO | 1,030 miles | 2 stops |
| San Francisco, CA | Las Vegas, NV | 570 miles | 1 stop |
| Atlanta, GA | Dallas, TX | 780 miles | 1-2 stops |
| Philadelphia, PA | Detroit, MI | 590 miles | 1 stop |
| Minneapolis, MN | Kansas City, MO | 440 miles | 0-1 stops |
| Portland, OR | Salt Lake City, UT | 770 miles | 1-2 stops |
| Washington, DC | Chicago, IL | 700 miles | 1-2 stops |
| San Diego, CA | Albuquerque, NM | 670 miles | 1-2 stops |

### Sample Request Bodies for Postman

**Short Route (under 500 miles - no stops needed):**
```json
{
    "start": "Minneapolis, MN",
    "end": "Kansas City, MO"
}
```

**Medium Route (1,000-1,500 miles):**
```json
{
    "start": "Houston, TX",
    "end": "Denver, CO"
}
```

**Long Route (cross-country):**
```json
{
    "start": "New York, NY",
    "end": "Los Angeles, CA"
}
```

**Coastal Route:**
```json
{
    "start": "Boston, MA",
    "end": "Miami, FL"
}
```

**West Coast Route:**
```json
{
    "start": "Seattle, WA",
    "end": "San Diego, CA"
}
```

---

## Performance Considerations

### The Performance Problem

The original implementation had a critical performance issue. For each point along the route where fuel was needed, the algorithm would:

1. Iterate through all 7,500+ fuel stations
2. Calculate the geodesic distance for each station
3. Return the first station within range (ordered by price)

This resulted in thousands of expensive distance calculations per API call, causing timeouts for long routes.

### The Solution: Spatial Filtering

The optimized algorithm uses a two-phase approach:

**Phase 1: Bounding Box Filter (Database Level)**

Instead of checking all stations, first filter using simple latitude/longitude bounds:

```python
lat_delta = max_distance_miles / 69.0
lng_delta = max_distance_miles / (69.0 * cos(radians(latitude)))

nearby_stations = stations.filter(
    latitude__gte=center_lat - lat_delta,
    latitude__lte=center_lat + lat_delta,
    longitude__gte=center_lng - lng_delta,
    longitude__lte=center_lng + lng_delta
)
```

**Why 69.0?** One degree of latitude equals approximately 69 miles. Longitude varies by latitude (due to Earth's curvature), so we multiply by cos(latitude).

This filter reduces the candidate set from 7,500 stations to approximately 50-100 stations.

**Phase 2: Geodesic Distance Verification**

For the small set of candidates, calculate the actual geodesic distance to verify they are within range.

### Performance Comparison

| Metric | Before Optimization | After Optimization |
|--------|--------------------|--------------------|
| Distance calculations per stop | ~7,500 | ~50-100 |
| API response time (cross-country) | Timeout (>5 min) | ~10 seconds |
| Scalability | Poor | Good |

### Future Optimizations

1. **Database indexing:** Add indexes on latitude and longitude columns for faster queries
2. **Caching:** Cache geocoding results for common locations
3. **Spatial database:** Use PostGIS for native spatial queries
4. **Async processing:** Process long routes asynchronously with job queues

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Django | 4.2+ | Web framework |
| djangorestframework | 3.14+ | API framework |
| geopy | 2.4+ | Geocoding and distance calculations |
| requests | 2.31+ | HTTP client for OSRM API |

---

## API Quick Reference

| Endpoint | Method | Purpose |
|----------|--------|---------|
| /api/route/ | POST | Calculate optimal fuel stops |
| /api/health/ | GET | Check API status |

**Base URL:** http://127.0.0.1:8000

---

## Summary

This API solves the real-world problem of minimizing fuel costs for long-distance road trips by:

1. Using geocoding to convert addresses to coordinates
2. Calculating driving routes using the OSRM API
3. Applying a greedy optimization algorithm to select the cheapest fuel stations
4. Employing spatial filtering for efficient station searches

The result is a practical, efficient solution that helps drivers save money on fuel across cross-country journeys.
