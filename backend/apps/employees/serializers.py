from rest_framework import serializers
from apps.accounts.serializers import UserSerializer
from .models import Employee, Department


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'


class EmployeeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    department_name = serializers.CharField(source='department.name', read_only=True)
    specialty_display = serializers.CharField(source='get_specialty_display', read_only=True)
    total_repairs = serializers.IntegerField(read_only=True)
    completed_repairs = serializers.IntegerField(read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id', 'user', 'department', 'department_name', 'specialty', 'specialty_display',
            'employee_id', 'hire_date', 'salary', 'commission_rate', 'is_active',
            'work_schedule', 'notes', 'total_repairs', 'completed_repairs', 'created_at',
        ]
        read_only_fields = ['created_at']


class EmployeeCreateSerializer(serializers.Serializer):
    """Créer un employé avec son compte utilisateur.

    username et employee_id sont optionnels : s'ils ne sont pas fournis
    (le formulaire admin ne les demande pas), ils sont générés
    automatiquement à partir de l'email / d'un compteur.
    """
    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    phone = serializers.CharField(required=False, allow_blank=True)
    department = serializers.PrimaryKeyRelatedField(queryset=Department.objects.all(), required=False, allow_null=True)
    specialty = serializers.ChoiceField(choices=Employee.Specialty.choices)
    employee_id = serializers.CharField(required=False, allow_blank=True)
    hire_date = serializers.DateField()
    salary = serializers.DecimalField(max_digits=10, decimal_places=2, required=False, allow_null=True)

    def validate_email(self, value):
        from apps.accounts.models import User
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Un compte avec cet email existe déjà.")
        return value

    def create(self, validated_data):
        from apps.accounts.models import User

        # username auto-généré depuis l'email si non fourni
        username = validated_data.pop('username', '') or validated_data['email'].split('@')[0]
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        # employee_id auto-généré (EMP-XXX) si non fourni
        employee_id = validated_data.pop('employee_id', '')
        if not employee_id:
            employee_id = f"EMP-{Employee.objects.count() + 1:03d}"
            while Employee.objects.filter(employee_id=employee_id).exists():
                employee_id = f"EMP-{int(employee_id.split('-')[1]) + 1:03d}"

        user_data = {
            'username': username,
            'email': validated_data.pop('email'),
            'first_name': validated_data.pop('first_name'),
            'last_name': validated_data.pop('last_name'),
            'phone': validated_data.pop('phone', ''),
            'role': User.Role.EMPLOYEE,
        }
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **user_data)
        employee = Employee.objects.create(user=user, employee_id=employee_id, **validated_data)
        return employee
