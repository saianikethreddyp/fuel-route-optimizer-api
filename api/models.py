"""
FuelStation model for storing fuel station data with geolocation.
"""
from django.db import models


class FuelStation(models.Model):
    """Model representing a fuel station with location and pricing data."""
    
    opis_id = models.IntegerField(db_index=True)
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=2, db_index=True)
    rack_id = models.IntegerField(null=True, blank=True)
    retail_price = models.DecimalField(max_digits=10, decimal_places=6)
    latitude = models.FloatField(null=True, blank=True, db_index=True)
    longitude = models.FloatField(null=True, blank=True, db_index=True)
    
    class Meta:
        ordering = ['state', 'city', 'name']
        indexes = [
            models.Index(fields=['latitude', 'longitude']),
            models.Index(fields=['retail_price']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.city}, {self.state} (${self.retail_price})"
    
    @property
    def has_coordinates(self):
        return self.latitude is not None and self.longitude is not None
