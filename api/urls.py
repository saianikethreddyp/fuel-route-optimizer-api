"""
URL configuration for the API app.
"""
from django.urls import path
from . import views

urlpatterns = [
    path('route/', views.optimize_route, name='optimize_route'),
    path('health/', views.health_check, name='health_check'),
]
