from django.db import models
from django.utils import timezone


class AppointmentSlot(models.Model):
    """Créneaux disponibles"""
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)
    max_appointments = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'appointment_slots'
        unique_together = ['employee', 'date', 'start_time']
        ordering = ['date', 'start_time']

    def __str__(self):
        return f"{self.employee} - {self.date} {self.start_time}"


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        CONFIRMED = 'confirmed', 'Confirmé'
        COMPLETED = 'completed', 'Terminé'
        CANCELLED = 'cancelled', 'Annulé'
        NO_SHOW = 'no_show', 'Absent'

    class Type(models.TextChoices):
        MAINTENANCE = 'maintenance', 'Entretien'
        REPAIR = 'repair', 'Réparation'
        INSPECTION = 'inspection', 'Inspection'
        TEST_DRIVE = 'test_drive', 'Essai'
        PURCHASE = 'purchase', 'Achat'
        OTHER = 'other', 'Autre'

    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='appointments')
    employee = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='appointments'
    )
    car = models.ForeignKey('cars.Car', on_delete=models.SET_NULL, null=True, blank=True)
    repair = models.OneToOneField(
        'repairs.Repair', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='appointment',
        help_text='Réparation liée (RDV dépôt véhicule)',
    )
    appointment_type = models.CharField(max_length=20, choices=Type.choices, default=Type.MAINTENANCE)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    description = models.TextField(blank=True, help_text='Motif du rendez-vous')
    notes = models.TextField(blank=True, help_text='Notes internes')
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointments'
        verbose_name = 'Rendez-vous'
        verbose_name_plural = 'Rendez-vous'
        ordering = ['-date', '-start_time']
        indexes = [
            models.Index(fields=['date', 'status']),
            models.Index(fields=['client']),
            models.Index(fields=['employee']),
        ]

    def __str__(self):
        return f"RDV #{self.pk} - {self.client} le {self.date}"
