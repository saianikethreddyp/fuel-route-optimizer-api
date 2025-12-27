"""
Serializers for the Fuel Route Optimizer API.
"""
from rest_framework import serializers


class RouteRequestSerializer(serializers.Serializer):
    """Serializer for route optimization request."""
    
    start = serializers.CharField(
        max_length=255,
        help_text="Starting location (city, state or address)"
    )
    end = serializers.CharField(
        max_length=255,
        help_text="Destination location (city, state or address)"
    )


class FuelStopSerializer(serializers.Serializer):
    """Serializer for a fuel stop along the route."""
    
    name = serializers.CharField()
    address = serializers.CharField()
    city = serializers.CharField()
    state = serializers.CharField()
    price_per_gallon = serializers.DecimalField(max_digits=10, decimal_places=2)
    gallons_needed = serializers.DecimalField(max_digits=10, decimal_places=2)
    cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    coordinates = serializers.ListField(
        child=serializers.FloatField(),
        min_length=2,
        max_length=2
    )
    distance_from_start_miles = serializers.DecimalField(max_digits=10, decimal_places=2)


class RouteInfoSerializer(serializers.Serializer):
    """Serializer for route information."""
    
    distance_miles = serializers.DecimalField(max_digits=10, decimal_places=2)
    duration_hours = serializers.DecimalField(max_digits=10, decimal_places=2)
    geometry = serializers.ListField(
        child=serializers.ListField(child=serializers.FloatField())
    )


class RouteResponseSerializer(serializers.Serializer):
    """Serializer for the complete route optimization response."""
    
    route = RouteInfoSerializer()
    fuel_stops = FuelStopSerializer(many=True)
    total_fuel_cost = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_gallons = serializers.DecimalField(max_digits=10, decimal_places=2)
    vehicle_range_miles = serializers.IntegerField()
    fuel_efficiency_mpg = serializers.IntegerField()
