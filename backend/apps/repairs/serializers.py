from rest_framework import serializers
from .models import Repair, RepairCategory, RepairStatusHistory


class RepairCategorySerializer(serializers.ModelSerializer):
    mechanic_name = serializers.SerializerMethodField()
    mechanic_specialty = serializers.SerializerMethodField()

    class Meta:
        model = RepairCategory
        fields = [
            'id', 'name', 'description', 'base_price', 'estimated_hours',
            'default_employee', 'mechanic_name', 'mechanic_specialty',
        ]

    def get_mechanic_name(self, obj):
        if obj.default_employee_id and obj.default_employee:
            return obj.default_employee.user.get_full_name()
        return None

    def get_mechanic_specialty(self, obj):
        if obj.default_employee_id and obj.default_employee:
            return obj.default_employee.get_specialty_display()
        return None


class RepairStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.get_full_name', read_only=True)

    class Meta:
        model = RepairStatusHistory
        fields = ['id', 'old_status', 'new_status', 'changed_by_name', 'notes', 'created_at']


class RepairSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    employee_name = serializers.CharField(source='assigned_employee.user.get_full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    total_labor_cost = serializers.FloatField(read_only=True)
    history = RepairStatusHistorySerializer(many=True, read_only=True)
    appointment_id = serializers.SerializerMethodField()
    appointment_date = serializers.SerializerMethodField()
    appointment_time = serializers.SerializerMethodField()
    appointment_status = serializers.SerializerMethodField()

    class Meta:
        model = Repair
        fields = [
            'id', 'client', 'client_name', 'assigned_employee', 'employee_name',
            'car', 'category', 'category_name',
            'client_car_brand', 'client_car_model', 'client_car_year',
            'client_car_registration', 'client_car_mileage',
            'description', 'diagnosis', 'work_done',
            'estimated_price', 'final_price', 'labor_hours', 'labor_rate',
            'total_labor_cost', 'status', 'status_display', 'priority', 'priority_display',
            'start_date', 'end_date', 'warranty_months', 'notes',
            'history', 'appointment_id', 'appointment_date', 'appointment_time', 'appointment_status',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']

    def _get_appointment(self, obj):
        try:
            return obj.appointment
        except Exception:
            return None

    def get_appointment_id(self, obj):
        appt = self._get_appointment(obj)
        return appt.id if appt else None

    def get_appointment_date(self, obj):
        appt = self._get_appointment(obj)
        return appt.date if appt else None

    def get_appointment_time(self, obj):
        appt = self._get_appointment(obj)
        return appt.start_time if appt else None

    def get_appointment_status(self, obj):
        appt = self._get_appointment(obj)
        return appt.get_status_display() if appt else None


class RepairCreateSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='assigned_employee.user.get_full_name', read_only=True)
    appointment_date = serializers.DateField(write_only=True)
    appointment_time = serializers.TimeField(write_only=True)
    appointment_id = serializers.IntegerField(read_only=True)
    appointment_date_display = serializers.DateField(read_only=True)
    appointment_time_display = serializers.TimeField(read_only=True)

    class Meta:
        model = Repair
        fields = [
            'id', 'category', 'car', 'client_car_brand', 'client_car_model',
            'client_car_year', 'client_car_registration', 'client_car_mileage',
            'description', 'priority', 'notes',
            'assigned_employee', 'employee_name',
            'appointment_date', 'appointment_time',
            'appointment_id', 'appointment_date_display', 'appointment_time_display',
        ]
        read_only_fields = [
            'id', 'assigned_employee', 'employee_name',
            'appointment_id', 'appointment_date_display', 'appointment_time_display',
        ]

    def validate_appointment_date(self, value):
        from django.utils import timezone
        if value < timezone.now().date():
            raise serializers.ValidationError('La date du rendez-vous ne peut pas être dans le passé.')
        return value

    def create(self, validated_data):
        from django.db import transaction
        from .services import resolve_mechanic_for_category, create_appointment_for_repair

        appointment_date = validated_data.pop('appointment_date')
        appointment_time = validated_data.pop('appointment_time')
        client = validated_data.pop('client', None)

        category = validated_data.get('category')
        mechanic = resolve_mechanic_for_category(category)
        if mechanic:
            validated_data['assigned_employee'] = mechanic
        if category:
            validated_data['estimated_price'] = category.base_price

        with transaction.atomic():
            repair = Repair.objects.create(client=client, **validated_data)
            appointment = create_appointment_for_repair(
                repair, client, appointment_date, appointment_time
            )
            repair._created_appointment = appointment
            return repair

    def to_representation(self, instance):
        data = super().to_representation(instance)
        appt = getattr(instance, '_created_appointment', None)
        if appt is None:
            try:
                appt = instance.appointment
            except Exception:
                appt = None
        if appt:
            data['appointment_id'] = appt.id
            data['appointment_date_display'] = appt.date
            data['appointment_time_display'] = appt.start_time
        return data
