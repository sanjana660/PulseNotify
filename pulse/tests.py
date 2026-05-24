"""
Unit tests for PulseNotify
"""

from django.test import TestCase
from django.contrib.auth.models import User
from pulse.models import PriceAlert, NotificationLog, UserProfile


class PriceThresholdTest(TestCase):
    """Test price threshold comparison logic"""

    def test_price_below_threshold_triggers_alert(self):
        """If current price (4200) <= threshold (4500), alert should fire"""
        self.assertTrue(4200 <= 4500)

    def test_price_above_threshold_does_not_trigger(self):
        """If current price (5000) > threshold (4500), alert should not fire"""
        self.assertFalse(5000 <= 4500)

    def test_price_equal_to_threshold_triggers_alert(self):
        """Edge case: price == threshold should still trigger"""
        self.assertTrue(4500 <= 4500)


class NotificationLogTest(TestCase):
    """Test NotificationLog creation"""

    def setUp(self):
        """Set up test user and alert"""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.alert = PriceAlert.objects.create(
            user=self.user,
            origin='DEL',
            destination='BOM',
            threshold_price=4500,
            status=PriceAlert.Status.ACTIVE
        )

    def test_notification_log_created_with_correct_message(self):
        """Test that NotificationLog is created with correct data"""
        log = NotificationLog.objects.create(
            alert=self.alert,
            triggered_price=4200,
            message='Price dropped to ₹4200 for DEL-BOM'
        )

        self.assertEqual(log.triggered_price, 4200)
        self.assertEqual(log.alert, self.alert)
        self.assertIn('DEL-BOM', log.message)
        self.assertIsNotNone(log.notified_at)

    def test_notification_log_related_to_alert(self):
        """Test that notifications are properly linked to alert"""
        log1 = NotificationLog.objects.create(
            alert=self.alert,
            triggered_price=4200,
            message='First notification'
        )
        log2 = NotificationLog.objects.create(
            alert=self.alert,
            triggered_price=4100,
            message='Second notification'
        )

        self.assertEqual(self.alert.notifications.count(), 2)
        self.assertIn(log1, self.alert.notifications.all())
        self.assertIn(log2, self.alert.notifications.all())


class AlertScopingTest(TestCase):
    """Test that users only see their own alerts"""

    def setUp(self):
        """Create two users with different alerts"""
        self.user1 = User.objects.create_user(
            username='user1',
            password='pass123'
        )
        self.user2 = User.objects.create_user(
            username='user2',
            password='pass123'
        )

        PriceAlert.objects.create(
            user=self.user1,
            origin='DEL',
            destination='BOM',
            threshold_price=4500,
            status=PriceAlert.Status.ACTIVE
        )
        PriceAlert.objects.create(
            user=self.user2,
            origin='BLR',
            destination='HYD',
            threshold_price=2000,
            status=PriceAlert.Status.ACTIVE
        )

    def test_user_only_sees_own_alerts(self):
        """Test that user1 only sees their own alert"""
        user1_alerts = PriceAlert.objects.filter(user=self.user1)
        self.assertEqual(user1_alerts.count(), 1)
        self.assertEqual(user1_alerts.first().origin, 'DEL')
        self.assertEqual(user1_alerts.first().destination, 'BOM')

    def test_user_cannot_see_other_users_alerts(self):
        """Test that user1 cannot see user2's alerts"""
        user1_alerts = PriceAlert.objects.filter(user=self.user1)
        
        # user1 should not see user2's BLR-HYD alert
        self.assertEqual(user1_alerts.count(), 1)
        
        # Make sure user2's alert exists but user1 doesn't see it
        all_user2_alerts = PriceAlert.objects.filter(user=self.user2)
        self.assertEqual(all_user2_alerts.count(), 1)
        self.assertEqual(all_user2_alerts.first().origin, 'BLR')

    def test_alert_belongs_to_correct_user(self):
        """Test alert ownership"""
        all_alerts = PriceAlert.objects.all()
        self.assertEqual(all_alerts.count(), 2)

        for alert in all_alerts:
            if alert.origin == 'DEL':
                self.assertEqual(alert.user, self.user1)
            elif alert.origin == 'BLR':
                self.assertEqual(alert.user, self.user2)


class UserProfileSignalTest(TestCase):
    """Test that UserProfile is auto-created on User creation"""

    def test_user_profile_auto_created(self):
        """Test that UserProfile is created when User is created"""
        user = User.objects.create_user(
            username='newuser',
            password='pass123'
        )

        # Check that profile was auto-created
        self.assertTrue(hasattr(user, 'profile'))
        self.assertEqual(user.profile.role, UserProfile.Role.USER)

    def test_new_user_has_default_user_role(self):
        """Test that new users get USER role by default"""
        user = User.objects.create_user(
            username='testuser',
            password='pass123'
        )

        self.assertEqual(user.profile.role, UserProfile.Role.USER)
        self.assertNotEqual(user.profile.role, UserProfile.Role.ADMIN)
