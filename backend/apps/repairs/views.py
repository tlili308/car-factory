from rest_framework import generics, status, permissions, serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count
from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin
from .models import Repair, RepairCategory, RepairStatusHistory
from .serializers import RepairSerializer, RepairCreateSerializer, RepairCategorySerializer


class RepairCategoryListView(generics.ListCreateAPIView):
    queryset = RepairCategory.objects.select_related('default_employee__user').all()
    serializer_class = RepairCategorySerializer

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAdminUser()]
        return [permissions.AllowAny()]


class RepairListView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST' and self.request.user.role == 'client':
            return RepairCreateSerializer
        return RepairSerializer

    def get_queryset(self):
        user = self.request.user
        qs = Repair.objects.select_related(
            'client', 'assigned_employee__user', 'category', 'car', 'appointment'
        ).prefetch_related('history')
        if user.role == 'client':
            return qs.filter(client=user)
        if user.role == 'employee':
            return qs.filter(assigned_employee__user=user)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        # Un client soumet sa propre demande de réparation
        if user.role == 'client':
            serializer.save(client=user)
            return
        # Le personnel ne « remplit pas le formulaire » pour lui-même : il crée
        # une demande AU NOM d'un client (champ `client` obligatoire).
        from apps.accounts.models import User
        client_id = self.request.data.get('client')
        client = User.objects.filter(pk=client_id, role='client').first() if client_id else None
        if not client:
            raise serializers.ValidationError(
                {'client': "Le personnel ne peut pas remplir une demande de réparation pour lui-même : indiquez le client."}
            )
        serializer.save(client=client)


class RepairDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = RepairSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Repair.objects.select_related('client', 'assigned_employee__user', 'category', 'appointment').prefetch_related('history')
        if user.role == 'client':
            return qs.filter(client=user)
        if user.role == 'employee':
            return qs.filter(assigned_employee__user=user)
        return qs


class UpdateRepairStatusView(APIView):
    """Modifier le statut d'une réparation (Employé/Admin)"""
    permission_classes = [IsEmployeeOrAdmin]

    def post(self, request, pk):
        repair = generics.get_object_or_404(Repair, pk=pk)

        # Un employé ne peut modifier que les réparations qui lui sont assignées
        if request.user.role == 'employee' and (
            repair.assigned_employee is None
            or repair.assigned_employee.user_id != request.user.id
        ):
            return Response(
                {'error': "Cette réparation ne vous est pas assignée."},
                status=status.HTTP_403_FORBIDDEN,
            )

        new_status = request.data.get('status')
        notes = request.data.get('notes', '')

        if new_status not in dict(Repair.Status.choices):
            return Response({'error': 'Statut invalide.'}, status=status.HTTP_400_BAD_REQUEST)

        old_status = repair.status
        repair.status = new_status
        repair.save()

        RepairStatusHistory.objects.create(
            repair=repair,
            old_status=old_status,
            new_status=new_status,
            changed_by=request.user,
            notes=notes,
        )

        # Send notification to client
        from apps.notifications.tasks import send_repair_status_notification
        send_repair_status_notification.delay(repair.id, new_status)

        return Response({'message': 'Statut mis à jour.', 'status': new_status})


class AssignRepairView(APIView):
    """Assigner un employé à une réparation (Admin)"""
    permission_classes = [IsAdminUser]

    def post(self, request, pk):
        from apps.employees.models import Employee
        repair = generics.get_object_or_404(Repair, pk=pk)
        employee_id = request.data.get('employee_id')
        employee = generics.get_object_or_404(Employee, pk=employee_id)
        repair.assigned_employee = employee
        repair.save()
        return Response({'message': f'Réparation assignée à {employee.user.get_full_name()}.'})


class RepairStatsView(APIView):
    """Statistiques pour l'admin"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        stats = Repair.objects.aggregate(
            total=Count('id'),
            pending=Count('id', filter=Q(status=Repair.Status.PENDING)),
            diagnosed=Count('id', filter=Q(status=Repair.Status.DIAGNOSED)),
            in_progress=Count('id', filter=Q(status=Repair.Status.IN_PROGRESS)),
            completed=Count('id', filter=Q(status=Repair.Status.COMPLETED)),
            waiting_parts=Count('id', filter=Q(status=Repair.Status.WAITING_PARTS))
        )
        return Response(stats)
