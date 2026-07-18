from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Q
from django.utils import timezone
from datetime import timedelta
from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin
from .models import Appointment, AppointmentSlot
from .serializers import AppointmentSerializer, AppointmentCreateSerializer, AppointmentSlotSerializer


class AppointmentListView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST' and self.request.user.role == 'client':
            return AppointmentCreateSerializer
        return AppointmentSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Appointment.objects.select_related('client', 'employee__user', 'car', 'repair__category')
        if user.role == 'client':
            return qs.filter(client=user)
        elif user.role == 'employee':
            return qs.filter(employee__user=user)
        return qs

    def perform_create(self, serializer):
        if self.request.user.role == 'client':
            serializer.save(client=self.request.user)
        else:
            serializer.save()


class AppointmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ('admin', 'employee'):
            return Appointment.objects.all()
        return Appointment.objects.filter(client=user)


class CancelAppointmentView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        appointment = generics.get_object_or_404(Appointment, pk=pk)
        user = request.user
        if user.role == 'client' and appointment.client != user:
            return Response({'error': 'Non autorisé.'}, status=status.HTTP_403_FORBIDDEN)
        appointment.status = Appointment.Status.CANCELLED
        appointment.save()
        return Response({'message': 'Rendez-vous annulé.'})


class AvailableSlotsView(APIView):
    """Créneaux disponibles pour une date donnée"""
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        date = request.query_params.get('date')
        employee_id = request.query_params.get('employee')
        qs = AppointmentSlot.objects.filter(is_available=True)
        if date:
            qs = qs.filter(date=date)
        if employee_id:
            qs = qs.filter(employee_id=employee_id)
        serializer = AppointmentSlotSerializer(qs, many=True)
        return Response(serializer.data)


class TodayAppointmentsView(generics.ListAPIView):
    """Rendez-vous du jour"""
    serializer_class = AppointmentSerializer
    permission_classes = [IsEmployeeOrAdmin]

    def get_queryset(self):
        from django.utils import timezone
        today = timezone.now().date()
        user = self.request.user
        qs = Appointment.objects.filter(date=today).select_related('client', 'employee__user')
        if user.role == 'employee':
            qs = qs.filter(employee__user=user)
        return qs


class AppointmentStatsView(APIView):
    """Statistiques pour l'admin"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        today = timezone.now().date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        stats = Appointment.objects.aggregate(
            today_count=Count('id', filter=Q(date=today)),
            this_week=Count('id', filter=Q(date__range=[week_start, week_end])),
            pending=Count('id', filter=Q(status=Appointment.Status.PENDING)),
            confirmed=Count('id', filter=Q(status=Appointment.Status.CONFIRMED))
        )
        return Response({
            'today': stats['today_count'],
            'this_week': stats['this_week'],
            'pending': stats['pending'],
            'confirmed': stats['confirmed']
        })
