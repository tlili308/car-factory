"""
Rend les données de démo cohérentes pour l'espace employé :
  1. Crée un profil Employee pour chaque User role=employee qui n'en a pas.
  2. Assigne les réparations et rendez-vous non assignés à des employés (atelier).
Idempotent : relançable sans créer de doublons.
Usage : python fix_employee_demo.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'car_factory.settings.development')
django.setup()

from datetime import date
from apps.accounts.models import User
from apps.employees.models import Employee, Department
from apps.repairs.models import Repair
from apps.appointments.models import Appointment

dept, _ = Department.objects.get_or_create(name='Atelier Mécanique')

SPECIALTY = {
    'marc.dubois': 'mechanic', 'thomas.leroy': 'mechanic', 'laure.petit': 'technician',
    'julien.martin': 'salesperson', 'sophie.bernard': 'advisor', 'claire.moreau': 'admin',
}

profiles = {}
for u in User.objects.filter(role='employee').order_by('id'):
    emp, created = Employee.objects.get_or_create(
        user=u,
        defaults=dict(
            department=dept,
            specialty=SPECIALTY.get(u.username, 'mechanic'),
            employee_id=f'EMP-{u.id:03d}',
            hire_date=date(2021, 1, 1),
            is_active=True,
        ),
    )
    profiles[u.username] = emp
    print(f"  profil {u.username:16} -> {'créé' if created else 'existant'} ({emp.specialty})")

# Employés de l'atelier qui reçoivent le travail (mécanos / technicien)
workshop = [e for e in profiles.values() if e.specialty in ('mechanic', 'technician')]
if not workshop:
    workshop = list(Employee.objects.filter(specialty__in=['mechanic', 'technician']))

if workshop:
    unassigned_repairs = list(Repair.objects.filter(assigned_employee__isnull=True))
    for i, r in enumerate(unassigned_repairs):
        r.assigned_employee = workshop[i % len(workshop)]
        r.save(update_fields=['assigned_employee'])
    print(f"  réparations assignées : {len(unassigned_repairs)}")

    unassigned_appts = list(Appointment.objects.filter(employee__isnull=True))
    for i, a in enumerate(unassigned_appts):
        a.employee = workshop[i % len(workshop)]
        a.save(update_fields=['employee'])
    print(f"  rendez-vous assignés  : {len(unassigned_appts)}")
else:
    print("  ⚠ aucun employé d'atelier pour l'assignation")

print("OK — données employé cohérentes.")
