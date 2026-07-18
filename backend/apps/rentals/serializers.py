from rest_framework import serializers
from django.utils import timezone
from .models import Rental
from apps.cars.serializers import CarListSerializer
from apps.accounts.serializers import UserSerializer


class RentalSerializer(serializers.ModelSerializer):
    car_detail = CarListSerializer(source='car', read_only=True)
    client_detail = UserSerializer(source='client', read_only=True)
    duration_days = serializers.IntegerField(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    # client n'est pas obligatoire dans la requête : la vue le renseigne
    # automatiquement avec l'utilisateur connecté (corrige le 400 "client requis").
    client = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Rental
        fields = [
            'id', 'client', 'client_detail', 'car', 'car_detail',
            'start_date', 'end_date', 'pickup_location', 'return_location',
            'daily_rate', 'total_price', 'deposit', 'status', 'status_display',
            'notes', 'mileage_start', 'mileage_end', 'duration_days', 'created_at',
        ]
        read_only_fields = ['total_price', 'daily_rate', 'created_at']

    def validate(self, attrs):
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        car = attrs.get('car') or (self.instance.car if self.instance else None)

        if start_date and end_date:
            if start_date < timezone.now().date():
                raise serializers.ValidationError(
                    {'start_date': 'La date de début ne peut pas être dans le passé.'})
            if end_date <= start_date:
                raise serializers.ValidationError(
                    {'end_date': 'La date de fin doit être après la date de début.'})

        # La voiture doit être proposée à la location avec un tarif défini
        # (vérifié uniquement à la création — pas sur une simple MAJ de statut)
        if self.instance is None and car is not None:
            if not car.is_for_rent:
                raise serializers.ValidationError(
                    {'car': "Ce véhicule n'est pas disponible à la location."})
            if not car.rental_price_per_day:
                raise serializers.ValidationError(
                    {'car': "Aucun tarif journalier n'est défini pour ce véhicule."})

        # Vérification des chevauchements de dates
        if car is not None and start_date and end_date:
            exclude_id = self.instance.pk if self.instance else None
            if not Rental.check_availability(car, start_date, end_date, exclude_id):
                raise serializers.ValidationError(
                    "Ce véhicule n'est pas disponible pour les dates sélectionnées.")

        return attrs

    def create(self, validated_data):
        car = validated_data['car']
        validated_data['daily_rate'] = car.rental_price_per_day
        rental = Rental(**validated_data)
        rental.calculate_total()
        rental.save()
        return rental


class RentalAvailabilitySerializer(serializers.Serializer):
    car_id = serializers.IntegerField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
