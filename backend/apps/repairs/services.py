"""Assignation automatique des mécaniciens selon la catégorie de réparation."""
from apps.employees.models import Employee


# Spécialité par défaut si aucun mécanicien dédié n'est configuré sur la catégorie
_CATEGORY_SPECIALTY = {
    'climatisation': Employee.Specialty.TECHNICIAN,
    'électronique': Employee.Specialty.TECHNICIAN,
    'diagnostic': Employee.Specialty.TECHNICIAN,
}


def resolve_mechanic_for_category(category):
    """
    Retourne le mécanicien assigné à une catégorie.
    Priorité : default_employee de la catégorie → spécialité déduite du nom →
    mécanicien actif le moins chargé.
    """
    if category is None:
        return _least_busy_mechanic(Employee.Specialty.MECHANIC)

    if category.default_employee_id and category.default_employee.is_active:
        return category.default_employee

    name_lower = category.name.lower()
    for keyword, specialty in _CATEGORY_SPECIALTY.items():
        if keyword in name_lower:
            employee = _least_busy_mechanic(specialty)
            if employee:
                return employee

    return _least_busy_mechanic(Employee.Specialty.MECHANIC)


def _least_busy_mechanic(specialty):
    """Mécanicien actif avec le moins de réparations en cours (non terminées)."""
    from .models import Repair

    active_statuses = [
        Repair.Status.PENDING,
        Repair.Status.DIAGNOSED,
        Repair.Status.IN_PROGRESS,
        Repair.Status.WAITING_PARTS,
    ]
    candidates = (
        Employee.objects.filter(is_active=True, specialty=specialty)
        .select_related('user')
        .order_by('id')
    )
    if not candidates.exists() and specialty != Employee.Specialty.MECHANIC:
        candidates = (
            Employee.objects.filter(is_active=True, specialty=Employee.Specialty.MECHANIC)
            .select_related('user')
            .order_by('id')
        )
    if not candidates.exists():
        return None

    best = None
    best_count = None
    for emp in candidates:
        count = emp.repairs.filter(status__in=active_statuses).count()
        if best is None or count < best_count:
            best = emp
            best_count = count
    return best


def create_appointment_for_repair(repair, client, appointment_date, start_time):
    """Crée un rendez-vous lié à une demande de réparation."""
    from datetime import datetime, timedelta
    from django.utils.dateparse import parse_time
    from apps.appointments.models import Appointment

    if isinstance(start_time, str):
        start_time = parse_time(start_time)

    end_time = (datetime.combine(appointment_date, start_time) + timedelta(hours=1)).time()
    vehicle = ''
    if repair.client_car_brand:
        vehicle = f" — {repair.client_car_brand} {repair.client_car_model or ''}".strip()
    category_label = repair.category.name if repair.category_id else 'Réparation'
    description = f"Dépôt véhicule · {category_label}{vehicle}"

    return Appointment.objects.create(
        client=client,
        employee=repair.assigned_employee,
        car=repair.car,
        repair=repair,
        appointment_type=Appointment.Type.REPAIR,
        date=appointment_date,
        start_time=start_time,
        end_time=end_time,
        description=description,
        status=Appointment.Status.PENDING,
    )
