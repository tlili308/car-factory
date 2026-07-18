"""Assigne un mécanicien dédié à chaque catégorie de réparation."""
from django.db import migrations

CATEGORY_MECHANICS = {
    'Vidange & Filtres': 'marc.dubois',
    'Freinage': 'thomas.leroy',
    'Distribution': 'marc.dubois',
    'Embrayage': 'thomas.leroy',
    'Suspension & Direction': 'thomas.leroy',
    'Électronique & Diagnostic': 'laure.petit',
    'Climatisation': 'laure.petit',
    'Carrosserie': 'marc.dubois',
    'Pneumatiques': 'thomas.leroy',
    'Révision complète': 'marc.dubois',
}


def assign_mechanics(apps, schema_editor):
    RepairCategory = apps.get_model('repairs', 'RepairCategory')
    Employee = apps.get_model('employees', 'Employee')
    User = apps.get_model('accounts', 'User')

    employees = {}
    for username in set(CATEGORY_MECHANICS.values()):
        user = User.objects.filter(username=username).first()
        if user:
            emp = Employee.objects.filter(user_id=user.id).first()
            if emp:
                employees[username] = emp

    for cat_name, username in CATEGORY_MECHANICS.items():
        cat = RepairCategory.objects.filter(name=cat_name).first()
        emp = employees.get(username)
        if cat and emp:
            cat.default_employee_id = emp.id
            cat.save(update_fields=['default_employee_id'])


class Migration(migrations.Migration):

    dependencies = [
        ('repairs', '0002_repaircategory_default_employee'),
        ('employees', '0001_initial'),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(assign_mechanics, migrations.RunPython.noop),
    ]
