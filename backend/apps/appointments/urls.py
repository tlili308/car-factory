from django.urls import path
from . import views

urlpatterns = [
    path('', views.AppointmentListView.as_view(), name='appointment-list'),
    path('today/', views.TodayAppointmentsView.as_view(), name='appointment-today'),
    path('slots/', views.AvailableSlotsView.as_view(), name='appointment-slots'),
    path('stats/', views.AppointmentStatsView.as_view(), name='appointment-stats'),
    path('<int:pk>/', views.AppointmentDetailView.as_view(), name='appointment-detail'),
    path('<int:pk>/cancel/', views.CancelAppointmentView.as_view(), name='appointment-cancel'),
]
