from rest_framework import generics, status, permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Sum, Count
from django.utils import timezone
from django.db.models.functions import TruncDate
from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin
from .models import Rental
from .serializers import RentalSerializer, RentalAvailabilitySerializer


class RentalListCreateView(generics.ListCreateAPIView):
    serializer_class = RentalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'employee'):
            return Rental.objects.select_related('client', 'car__brand', 'car__model').all()
        return Rental.objects.filter(client=user).select_related('car__brand', 'car__model')

    def perform_create(self, serializer):
        user = self.request.user
        # Un client loue pour lui-même
        if user.role == 'client':
            serializer.save(client=user)
            return
        # Le personnel ne loue pas pour lui-même : il crée la location AU NOM
        # d'un client (champ `client` obligatoire).
        from apps.accounts.models import User
        client_id = self.request.data.get('client')
        client = User.objects.filter(pk=client_id, role='client').first() if client_id else None
        if not client:
            raise serializers.ValidationError(
                {'client': "Sélectionnez le client : le personnel ne peut pas louer pour lui-même."}
            )
        serializer.save(client=client)


class RentalDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = RentalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'employee'):
            return Rental.objects.all()
        return Rental.objects.filter(client=user)


class CancelRentalView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        rental = generics.get_object_or_404(Rental, pk=pk)
        user = request.user
        if user.role == 'client' and rental.client != user:
            return Response({'error': 'Non autorisé.'}, status=status.HTTP_403_FORBIDDEN)
        if rental.status in (Rental.Status.COMPLETED, Rental.Status.CANCELLED):
            return Response({'error': 'Cette location ne peut pas être annulée.'}, status=status.HTTP_400_BAD_REQUEST)
        rental.status = Rental.Status.CANCELLED
        rental.save()
        return Response({'message': 'Location annulée.'})


class CheckAvailabilityView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RentalAvailabilitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        available = Rental.check_availability(data['car_id'], data['start_date'], data['end_date'])
        return Response({'available': available})


class RentalCalendarView(APIView):
    """Dates réservées pour une voiture"""
    permission_classes = [permissions.AllowAny]

    def get(self, request, car_id):
        rentals = Rental.objects.filter(
            car_id=car_id,
            status__in=[Rental.Status.CONFIRMED, Rental.Status.ACTIVE]
        ).values('start_date', 'end_date')
        return Response(list(rentals))


class RentalStatsView(APIView):
    """Statistiques pour l'admin"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        total = Rental.objects.count()
        active = Rental.objects.filter(status=Rental.Status.ACTIVE).count()
        upcoming = Rental.objects.filter(
            status__in=[Rental.Status.PENDING, Rental.Status.CONFIRMED],
            start_date__gt=today
        ).count()
        revenue_data = Rental.objects.filter(
            status__in=[Rental.Status.COMPLETED, Rental.Status.ACTIVE]
        ).aggregate(total_revenue=Sum('total_price'))
        total_revenue = revenue_data['total_revenue'] or 0
        return Response({
            'total': total,
            'active': active,
            'upcoming': upcoming,
            'total_revenue': total_revenue
        })
