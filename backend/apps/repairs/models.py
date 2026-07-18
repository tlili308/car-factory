from django.db import models


class RepairCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=1, default=1)
    default_employee = models.ForeignKey(
        'employees.Employee',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='repair_categories',
        help_text='Mécanicien dédié à cette prestation',
    )

    class Meta:
        db_table = 'repair_categories'
        verbose_name = 'Catégorie de réparation'

    def __str__(self):
        return self.name


class Repair(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        DIAGNOSED = 'diagnosed', 'Diagnostiqué'
        IN_PROGRESS = 'in_progress', 'En cours'
        WAITING_PARTS = 'waiting_parts', 'En attente de pièces'
        COMPLETED = 'completed', 'Terminé'
        DELIVERED = 'delivered', 'Livré'
        CANCELLED = 'cancelled', 'Annulé'

    class Priority(models.TextChoices):
        LOW = 'low', 'Faible'
        NORMAL = 'normal', 'Normale'
        HIGH = 'high', 'Haute'
        URGENT = 'urgent', 'Urgente'

    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='repairs')
    assigned_employee = models.ForeignKey(
        'employees.Employee', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='repairs'
    )
    car = models.ForeignKey('cars.Car', on_delete=models.SET_NULL, null=True, blank=True, related_name='repairs')
    category = models.ForeignKey(RepairCategory, on_delete=models.SET_NULL, null=True, related_name='repairs')
    # Client vehicle info if not in stock
    client_car_brand = models.CharField(max_length=100, blank=True)
    client_car_model = models.CharField(max_length=100, blank=True)
    client_car_year = models.PositiveIntegerField(null=True, blank=True)
    client_car_registration = models.CharField(max_length=20, blank=True)
    client_car_mileage = models.PositiveIntegerField(null=True, blank=True)
    description = models.TextField(help_text='Description du problème')
    diagnosis = models.TextField(blank=True, help_text='Diagnostic technique')
    work_done = models.TextField(blank=True, help_text='Travaux effectués')
    estimated_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    labor_hours = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    labor_rate = models.DecimalField(max_digits=8, decimal_places=2, default=75.00)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.NORMAL)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    warranty_months = models.PositiveIntegerField(default=3)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'repairs'
        verbose_name = 'Réparation'
        verbose_name_plural = 'Réparations'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['priority']),
            models.Index(fields=['client']),
            models.Index(fields=['assigned_employee']),
        ]

    def __str__(self):
        return f"Réparation #{self.pk} - {self.client}"

    @property
    def total_labor_cost(self):
        if self.labor_hours and self.labor_rate:
            return float(self.labor_hours) * float(self.labor_rate)
        return 0


class RepairStatusHistory(models.Model):
    """Historique des changements de statut"""
    repair = models.ForeignKey(Repair, on_delete=models.CASCADE, related_name='history')
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'repair_status_history'
        ordering = ['-created_at']
