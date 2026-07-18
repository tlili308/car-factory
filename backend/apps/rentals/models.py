from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Rental(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        CONFIRMED = 'confirmed', 'Confirmée'
        ACTIVE = 'active', 'En cours'
        COMPLETED = 'completed', 'Terminée'
        CANCELLED = 'cancelled', 'Annulée'

    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='rentals')
    car = models.ForeignKey('cars.Car', on_delete=models.CASCADE, related_name='rentals')
    start_date = models.DateField()
    end_date = models.DateField()
    pickup_location = models.CharField(max_length=255, blank=True)
    return_location = models.CharField(max_length=255, blank=True)
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)
    mileage_start = models.PositiveIntegerField(null=True, blank=True)
    mileage_end = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'rentals'
        verbose_name = 'Location'
        verbose_name_plural = 'Locations'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['start_date', 'end_date']),
            models.Index(fields=['client']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"Location #{self.pk} - {self.car} par {self.client}"

    @property
    def duration_days(self):
        return (self.end_date - self.start_date).days

    def calculate_total(self):
        self.total_price = self.daily_rate * self.duration_days
        return self.total_price

    @classmethod
    def check_availability(cls, car, start_date, end_date, exclude_id=None):
        qs = cls.objects.filter(
            car=car,
            status__in=[cls.Status.CONFIRMED, cls.Status.ACTIVE],
            start_date__lt=end_date,
            end_date__gt=start_date,
        )
        if exclude_id:
            qs = qs.exclude(pk=exclude_id)
        return not qs.exists()
