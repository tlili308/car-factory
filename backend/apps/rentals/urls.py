from django.urls import path
from . import views

urlpatterns = [
    path('', views.RentalListCreateView.as_view(), name='rental-list'),
    path('<int:pk>/', views.RentalDetailView.as_view(), name='rental-detail'),
    path('<int:pk>/cancel/', views.CancelRentalView.as_view(), name='rental-cancel'),
    path('availability/', views.CheckAvailabilityView.as_view(), name='rental-availability'),
    path('calendar/<int:car_id>/', views.RentalCalendarView.as_view(), name='rental-calendar'),
    path('stats/', views.RentalStatsView.as_view(), name='rental-stats'),
]
