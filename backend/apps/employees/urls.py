from django.urls import path
from . import views

urlpatterns = [
    path('departments/', views.DepartmentListView.as_view(), name='department-list'),
    path('', views.EmployeeListView.as_view(), name='employee-list'),
    path('create/', views.EmployeeCreateView.as_view(), name='employee-create'),
    path('me/', views.MyEmployeeProfileView.as_view(), name='employee-profile'),
    path('stats/', views.EmployeeStatsView.as_view(), name='employee-stats'),
    path('<int:pk>/', views.EmployeeDetailView.as_view(), name='employee-detail'),
]
