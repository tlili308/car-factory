from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin
from .models import Employee, Department
from .serializers import EmployeeSerializer, EmployeeCreateSerializer, DepartmentSerializer


class DepartmentListView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsEmployeeOrAdmin]


class EmployeeListView(generics.ListAPIView):
    serializer_class = EmployeeSerializer
    permission_classes = [IsEmployeeOrAdmin]
    filterset_fields = ['specialty', 'is_active', 'department']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'employee_id']

    def get_queryset(self):
        return Employee.objects.select_related('user', 'department').filter(is_active=True)


class EmployeeCreateView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = EmployeeCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        employee = serializer.save()
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_201_CREATED)


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.select_related('user', 'department')
    serializer_class = EmployeeSerializer
    permission_classes = [IsAdminUser]


class MyEmployeeProfileView(generics.RetrieveUpdateAPIView):
    """Profil employé connecté"""
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user.employee_profile


class EmployeeStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.db.models import Count
        return Response({
            'total': Employee.objects.count(),
            'active': Employee.objects.filter(is_active=True).count(),
            'by_specialty': list(
                Employee.objects.values('specialty').annotate(count=Count('id'))
            ),
            'by_department': list(
                Employee.objects.values('department__name').annotate(count=Count('id'))
            ),
        })
