from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'departments'
        verbose_name = 'Département'

    def __str__(self):
        return self.name


class Employee(models.Model):
    class Specialty(models.TextChoices):
        MECHANIC = 'mechanic', 'Mécanicien'
        ELECTRICIAN = 'electrician', 'Électricien'
        SALESPERSON = 'salesperson', 'Vendeur'
        ADVISOR = 'advisor', 'Conseiller'
        MANAGER = 'manager', 'Responsable'
        ADMIN = 'admin', 'Administratif'
        TECHNICIAN = 'technician', 'Technicien'

    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='employee_profile')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    specialty = models.CharField(max_length=20, choices=Specialty.choices, default=Specialty.MECHANIC)
    employee_id = models.CharField(max_length=20, unique=True)
    hire_date = models.DateField()
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='% commission')
    is_active = models.BooleanField(default=True)
    work_schedule = models.JSONField(default=dict, blank=True, help_text='Horaires de travail')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'employees'
        verbose_name = 'Employé'
        verbose_name_plural = 'Employés'
        indexes = [
            models.Index(fields=['specialty']),
            models.Index(fields=['is_active']),
            models.Index(fields=['department']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.specialty})"

    @property
    def full_name(self):
        return self.user.get_full_name()

    @property
    def email(self):
        return self.user.email

    @property
    def total_repairs(self):
        return self.repairs.count()

    @property
    def completed_repairs(self):
        return self.repairs.filter(status='completed').count()
