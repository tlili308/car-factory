"""
Synchronise la disponibilité d'une voiture avec ses locations.
Une voiture ayant une location CONFIRMÉE ou ACTIVE passe en statut « En location »
et disparaît donc automatiquement du catalogue (qui ne montre que les voitures
disponibles). Dès que la location se termine/s'annule, la voiture redevient disponible.
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from .models import Rental

BOOKED_STATUSES = [Rental.Status.CONFIRMED, Rental.Status.ACTIVE]


def sync_car_availability(car):
    if car is None:
        return
    from apps.cars.models import Car
    is_booked = Rental.objects.filter(car=car, status__in=BOOKED_STATUSES).exists()
    # update() évite de déclencher Car.save() (slug, etc.) et toute récursion
    if is_booked and car.status == Car.Status.AVAILABLE:
        Car.objects.filter(pk=car.pk).update(status=Car.Status.RENTAL)
    elif not is_booked and car.status == Car.Status.RENTAL:
        Car.objects.filter(pk=car.pk).update(status=Car.Status.AVAILABLE)


@receiver(post_save, sender=Rental)
def rental_saved(sender, instance, **kwargs):
    sync_car_availability(instance.car)


@receiver(post_delete, sender=Rental)
def rental_deleted(sender, instance, **kwargs):
    sync_car_availability(instance.car)
