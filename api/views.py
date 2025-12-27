"""
API views for the Fuel Route Optimizer.
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .serializers import RouteRequestSerializer, RouteResponseSerializer
from .services import RouteOptimizationService


@api_view(['POST'])
def optimize_route(request):
    """
    Calculate optimal fuel stops for a route.
    
    Takes start and end locations (within USA) and returns:
    - Route map geometry
    - Optimal fuel stops (cheapest options considering 500-mile range)
    - Total fuel cost (assuming 10 mpg)
    
    Request body:
    {
        "start": "New York, NY",
        "end": "Los Angeles, CA"
    }
    """
    serializer = RouteRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            {"error": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = RouteOptimizationService()
        result = service.optimize_route(
            start_location=serializer.validated_data['start'],
            end_location=serializer.validated_data['end']
        )
        
        response_serializer = RouteResponseSerializer(data=result)
        if response_serializer.is_valid():
            return Response(response_serializer.validated_data)
        else:
            # Return raw result if serialization fails
            return Response(result)
            
    except ValueError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        return Response(
            {"error": f"An error occurred: {str(e)}"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """Health check endpoint."""
    from .models import FuelStation
    
    station_count = FuelStation.objects.count()
    geocoded_count = FuelStation.objects.exclude(latitude__isnull=True).count()
    
    return Response({
        "status": "healthy",
        "total_stations": station_count,
        "geocoded_stations": geocoded_count
    })
