from rest_framework import serializers
from .models import Appointment, AppointmentSlot


class AppointmentSlotSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)

    class Meta:
        model = AppointmentSlot
        fields = ['id', 'employee', 'employee_name', 'date', 'start_time', 'end_time', 'is_available']


class AppointmentSerializer(serializers.ModelSerializer):
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    employee_name = serializers.CharField(source='employee.user.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    type_display = serializers.CharField(source='get_appointment_type_display', read_only=True)
    repair_id = serializers.SerializerMethodField()
    repair_category = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            'id', 'client', 'client_name', 'employee', 'employee_name',
            'car', 'repair', 'repair_id', 'repair_category',
            'appointment_type', 'type_display', 'date', 'start_time', 'end_time',
            'status', 'status_display', 'description', 'notes', 'created_at',
        ]
        read_only_fields = ['created_at']

    def get_repair_id(self, obj):
        return obj.repair_id

    def get_repair_category(self, obj):
        if obj.repair_id and obj.repair and obj.repair.category_id:
            return obj.repair.category.name
        return None

    def validate(self, attrs):
        date = attrs.get('date')
        from django.utils import timezone
        if date and date < timezone.now().date():
            raise serializers.ValidationError({'date': 'La date ne peut pas être dans le passé.'})
        return attrs


class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ['employee', 'car', 'appointment_type', 'date', 'start_time', 'description']

    def validate(self, attrs):
        """Empêche un véhicule EN LOCATION d'être utilisé pour :
        - achat/financement (appointment_type=purchase)
        - essai/test-drive (appointment_type=test_drive)

        On bloque via le status de la voiture et via l'existence d'une
        location active/confirmée sur la période.
        """
        attrs = super().validate(attrs) if hasattr(super(), 'validate') else attrs

        appointment_type = attrs.get('appointment_type')
        car = attrs.get('car')
        if car and appointment_type in {Appointment.Type.PURCHASE, Appointment.Type.TEST_DRIVE}:
            # Véhicule déjà en statut location
            if car.status == car.Status.RENTAL:
                raise serializers.ValidationError(
                    {'car': "Ce véhicule est en location et ne peut pas être acheté ni essayé."}
                )

            # Location déjà réservée/active sur la période (même si l'app n'a
            # pas de période complète, on bloque sur des locations existantes)
            from apps.rentals.models import Rental
            booked = Rental.objects.filter(
                car=car,
                status__in=[Rental.Status.CONFIRMED, Rental.Status.ACTIVE],
            ).exists()
            if booked:
                raise serializers.ValidationError(
                    {'car': "Ce véhicule est réservé pour location et ne peut pas être acheté ni essayé."}
                )

        return attrs

