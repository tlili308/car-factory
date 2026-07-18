from django.urls import path
from . import views

urlpatterns = [
    path('', views.PaymentListView.as_view(), name='payment-list'),
    path('create/', views.PaymentCreateView.as_view(), name='payment-create'),
    path('stats/', views.PaymentStatsView.as_view(), name='payment-stats'),
    path('<int:pk>/', views.PaymentDetailView.as_view(), name='payment-detail'),
    path('invoices/<str:invoice_number>/download/', views.InvoiceDownloadView.as_view(), name='invoice-download'),
]
