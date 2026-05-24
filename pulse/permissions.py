"""
Permissions for PulseNotify API
"""

from rest_framework.permissions import BasePermission
from pulse.models import UserProfile


class IsAdminUser(BasePermission):
    """
    Permission to check if user is admin
    """
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'profile') and
            request.user.profile.role == UserProfile.Role.ADMIN
        )
