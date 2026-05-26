import logging
from decimal import Decimal

import requests
from celery import shared_task
from django.conf import settings

from .models import NotificationLog, PriceAlert

logger = logging.getLogger(__name__)


@shared_task
def check_prices():
    active_alerts = PriceAlert.objects.filter(status=PriceAlert.Status.ACTIVE)
    routes = active_alerts.values_list('origin', 'destination').distinct()

    for origin, destination in routes:
        route = f'{origin}-{destination}'
        try:
            response = requests.get(
                f'{settings.INTERNAL_BASE_URL}/api/flights/price/',
                params={'route': route},
                timeout=10,
            )
        except requests.RequestException as exc:
            logger.warning('Price feed request failed for %s: %s', route, exc)
            continue

        if response.status_code != 200:
            logger.warning('Price feed returned %s for %s', response.status_code, route)
            continue

        current_price = response.json().get('price')
        if current_price is None:
            continue

        route_alerts = active_alerts.filter(origin=origin, destination=destination)
        for alert in route_alerts:
            if Decimal(str(current_price)) <= alert.threshold_price:
                send_notification.delay(alert.id, current_price)


@shared_task
def send_notification(alert_id, triggered_price):
    alert = PriceAlert.objects.get(id=alert_id)
    if alert.status != PriceAlert.Status.ACTIVE:
        return 'Alert already inactive or triggered.'

    message = (
        f'Price alert triggered! {alert.origin}-{alert.destination} '
        f'is now ₹{triggered_price} - below your threshold of ₹{alert.threshold_price}'
    )
    NotificationLog.objects.create(
        alert=alert,
        triggered_price=triggered_price,
        message=message,
    )
    alert.status = PriceAlert.Status.TRIGGERED
    alert.save(update_fields=['status'])
    return message
