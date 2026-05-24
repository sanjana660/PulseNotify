"""
Serializers for PulseNotify API
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from pulse.models import UserProfile, PriceAlert, NotificationLog


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile"""
    class Meta:
        model = UserProfile
        fields = ['id', 'user_id', 'role', 'created_at']
        read_only_fields = ['id', 'created_at', 'user_id']


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'profile']
        read_only_fields = ['id']


class UserRegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, min_length=8)
    role = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ['username', 'password', 'email', 'role']

    def create(self, validated_data):
        """Create a new user"""
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', '')
        )
        return user


class PriceAlertSerializer(serializers.ModelSerializer):
    """Serializer for PriceAlert model"""
    origin = serializers.CharField(max_length=10)
    destination = serializers.CharField(max_length=10)
    threshold_price = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = PriceAlert
        fields = ['id', 'origin', 'destination', 'threshold_price', 'status', 'created_at']
        read_only_fields = ['id', 'created_at']

    def create(self, validated_data):
        """Create alert scoped to current user"""
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class NotificationLogSerializer(serializers.ModelSerializer):
    """Serializer for NotificationLog model"""
    class Meta:
        model = NotificationLog
        fields = ['id', 'alert', 'triggered_price', 'message', 'notified_at']
        read_only_fields = ['id', 'notified_at']
