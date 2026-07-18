from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.RepairCategoryListView.as_view(), name='repair-category-list'),
    path('', views.RepairListView.as_view(), name='repair-list'),
    path('<int:pk>/', views.RepairDetailView.as_view(), name='repair-detail'),
    path('<int:pk>/status/', views.UpdateRepairStatusView.as_view(), name='repair-status'),
    path('<int:pk>/assign/', views.AssignRepairView.as_view(), name='repair-assign'),
    path('stats/', views.RepairStatsView.as_view(), name='repair-stats'),
]
