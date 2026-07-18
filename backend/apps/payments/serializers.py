from rest_framework import serializers
from .models import Payment, Invoice


class PaymentSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    method_display = serializers.CharField(source='get_method_display', read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'transaction_id', 'order', 'rental', 'client', 'client_name',
            'amount', 'currency', 'method', 'method_display', 'status', 'status_display',
            'gateway_reference', 'notes', 'paid_at', 'created_at',
        ]
        read_only_fields = ['transaction_id', 'paid_at', 'created_at']


class PaymentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['order', 'rental', 'amount', 'method', 'notes']


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = ['id', 'invoice_number', 'pdf_file', 'issued_at', 'payment']
