"""
Models for PulseNotify - Flight Price Monitoring System
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
	"""
	Extended user profile with role management
	"""
	class Role(models.TextChoices):
		ADMIN = 'admin', 'Admin'
		USER = 'user', 'User'

	user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
	role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f'{self.user.username} - {self.get_role_display()}'

	class Meta:
		ordering = ['-created_at']


class PriceAlert(models.Model):
	"""
	User's price alert for a flight route
	"""
	class Status(models.TextChoices):
		ACTIVE = 'active', 'Active'
		INACTIVE = 'inactive', 'Inactive'
		TRIGGERED = 'triggered', 'Triggered'

	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts')
	origin = models.CharField(max_length=10, help_text='e.g., DEL, BOM')
	destination = models.CharField(max_length=10, help_text='e.g., BOM, HYD')
	threshold_price = models.DecimalField(max_digits=10, decimal_places=2)
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
	created_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f'{self.origin}-{self.destination} @ ₹{self.threshold_price}'

	class Meta:
		ordering = ['-created_at']


class NotificationLog(models.Model):
	"""
	Log of all notifications sent to users when alert is triggered
	"""
	alert = models.ForeignKey(PriceAlert, on_delete=models.CASCADE, related_name='notifications')
	triggered_price = models.DecimalField(max_digits=10, decimal_places=2)
	message = models.TextField()
	notified_at = models.DateTimeField(auto_now_add=True)

	def __str__(self):
		return f'Notification for {self.alert} - ₹{self.triggered_price}'

	class Meta:
		ordering = ['-notified_at']


# ==================== Signal Handlers ====================

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
	"""
	Signal to auto-create UserProfile when a User is created
	"""
	if created:
		UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
	"""
	Signal to save UserProfile when User is saved
	"""
	instance.profile.save()
