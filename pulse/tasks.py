"""
Celery tasks for PulseNotify
"""

import requests
from celery import shared_task
from pulse.models import PriceAlert, NotificationLog


@shared_task
def check_prices():
    """
    Celery Beat task - runs every 60 seconds
    Checks current prices for all active alerts and fires notifications if thresholds are met
    """
    # Get all distinct routes with active alerts
    active_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE)
    routes = active_alerts.values_list('origin', 'destination').distinct()

    for origin, destination in routes:
        route = f'{origin}-{destination}'

        # Call your own mock price endpoint
        try:
            response = requests.get(
                'http://localhost:8000/api/flights/price/',
                params={'route': route},
                timeout=5
            )
            if response.status_code != 200:
                continue

            current_price = response.json().get('price')
        except Exception as e:
            print(f'Error fetching price for {route}: {e}')
            continue

        # Check each active alert for this route
        route_alerts = active_alerts.filter(
            origin=origin, destination=destination
        )
        for alert in route_alerts:
            if current_price <= float(alert.threshold_price):
                send_notification.delay(alert.id, current_price)


@shared_task
def send_notification(alert_id, triggered_price):
    """
    Async task - fired when alert threshold is met
    Creates NotificationLog and marks alert as TRIGGERED
    """
    try:
        alert = PriceAlert.objects.get(id=alert_id)
        message = (
            f'Price alert triggered! {alert.origin}-{alert.destination} '
            f'is now ₹{triggered_price} - below your threshold of '
            f'₹{alert.threshold_price}'
        )

        NotificationLog.objects.create(
            alert=alert,
            triggered_price=triggered_price,
            message=message
        )

        # Mark alert as triggered so it doesn't fire again
        alert.status = PriceAlert.Status.TRIGGERED
        alert.save()

        print(f'Notification sent for alert {alert_id}: {message}')
    except PriceAlert.DoesNotExist:
        print(f'Alert {alert_id} does not exist')
    except Exception as e:
        print(f'Error sending notification for alert {alert_id}: {e}')
