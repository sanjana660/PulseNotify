"""
API Views for PulseNotify
"""

import random
import json
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Count, Q, Case, When, Value, CharField

from pulse.models import PriceAlert, NotificationLog, UserProfile
from pulse.serializers import (
    UserRegisterSerializer,
    UserSerializer,
    PriceAlertSerializer,
    NotificationLogSerializer
)
from pulse.permissions import IsAdminUser


# Mock flight prices
MOCK_PRICES = {
    'DEL-BOM': (3000, 7000),
    'BLR-HYD': (1500, 4000),
    'DEL-BLR': (4000, 9000),
    'BOM-GOA': (2000, 5000),
}


# ==================== AUTH ENDPOINTS ====================

@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def register(request):
    """
    Register a new user
    POST /api/auth/register/
    """
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Get JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'username': user.username,
            'email': user.email,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'role': user.profile.role
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request):
    """
    Login user
    POST /api/auth/login/
    """
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response(
            {'error': 'Username and password required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(username=username, password=password)
    if user is None:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)
    return Response({
        'username': user.username,
        'email': user.email,
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'role': user.profile.role
    }, status=status.HTTP_200_OK)


# ==================== ALERT ENDPOINTS ====================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_alert(request):
    """
    Create a price alert
    POST /api/alerts/
    """
    serializer = PriceAlertSerializer(
        data=request.data,
        context={'request': request}
    )
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_alerts(request):
    """
    List user's price alerts
    GET /api/alerts/
    """
    alerts = PriceAlert.objects.filter(user=request.user)
    serializer = PriceAlertSerializer(alerts, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def deactivate_alert(request, alert_id):
    """
    Deactivate an alert (set to INACTIVE)
    DELETE /api/alerts/<id>/
    """
    alert = get_object_or_404(PriceAlert, id=alert_id)
    
    # Check ownership
    if alert.user != request.user:
        return Response(
            {'error': 'Not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    alert.status = PriceAlert.Status.INACTIVE
    alert.save()

    return Response(
        {'status': 'inactive'},
        status=status.HTTP_200_OK
    )


# ==================== MOCK PRICE FEED ====================

@api_view(['GET'])
@authentication_classes([])
@permission_classes([AllowAny])
def get_flight_price(request):
    """
    Get mock flight price for a route
    GET /api/flights/price/?route=DEL-BOM
    """
    route = request.GET.get('route', '').upper()
    
    if route not in MOCK_PRICES:
        return Response(
            {'error': 'Route not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    price_range = MOCK_PRICES[route]
    price = random.randint(*price_range)

    return Response({
        'route': route,
        'price': price
    }, status=status.HTTP_200_OK)


# ==================== ADMIN SUMMARY ====================

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_summary(request):
    """
    Get admin summary of system-wide statistics
    GET /api/admin/summary/
    """
    # Get total and status-wise alert counts
    all_alerts = PriceAlert.objects.all()
    total_alerts = all_alerts.count()
    active_alerts = all_alerts.filter(status=PriceAlert.Status.ACTIVE).count()
    triggered_alerts = all_alerts.filter(status=PriceAlert.Status.TRIGGERED).count()

    # Get total notification count
    total_notifications = NotificationLog.objects.all().count()

    # Get top routes by alert count
    top_routes_data = all_alerts.values(
        'origin', 'destination'
    ).annotate(
        alert_count=Count('id')
    ).order_by('-alert_count')[:5]

    top_routes = [
        {
            'route': f"{item['origin']}-{item['destination']}",
            'alert_count': item['alert_count']
        }
        for item in top_routes_data
    ]

    return Response({
        'total_alerts': total_alerts,
        'active_alerts': active_alerts,
        'triggered_alerts': triggered_alerts,
        'total_notifications': total_notifications,
        'top_routes': top_routes
    }, status=status.HTTP_200_OK)
