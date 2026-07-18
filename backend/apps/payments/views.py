from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils import timezone
from apps.accounts.permissions import IsAdminUser
from .models import Payment, Invoice
from .serializers import PaymentSerializer, PaymentCreateSerializer, InvoiceSerializer


class PaymentListView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['status', 'method']
    ordering = ['-created_at']

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Payment.objects.select_related('client').all()
        return Payment.objects.filter(client=user)


class PaymentCreateView(generics.CreateAPIView):
    """Crée un paiement, le marque comme complété (simulation passerelle),
    génère la facture + son PDF, et tente d'envoyer l'email de confirmation."""
    serializer_class = PaymentCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = serializer.save(client=request.user)

        # Simulation du traitement de paiement (à remplacer par Stripe/PayPal réel)
        payment.status = Payment.Status.COMPLETED
        payment.paid_at = timezone.now()
        payment.save()

        # Si le paiement règle une commande, on la confirme
        if payment.order and payment.order.status == 'pending':
            payment.order.status = 'confirmed'
            payment.order.save(update_fields=['status'])

        # Génère la facture
        invoice = Invoice(payment=payment)
        invoice.generate_invoice_number()
        invoice.save()
        self._generate_pdf(invoice.id)
        self._send_email(payment.id)

        data = PaymentSerializer(payment, context={'request': request}).data
        data['invoice_number'] = invoice.invoice_number
        return Response(data, status=status.HTTP_201_CREATED)

    def _generate_pdf(self, invoice_id):
        """Génère le PDF. Utilise Celery si disponible, sinon exécution
        synchrone immédiate (cas dev/démo sans Redis)."""
        from apps.payments.tasks import generate_invoice_pdf
        try:
            generate_invoice_pdf.delay(invoice_id)
        except Exception:
            generate_invoice_pdf(invoice_id)

    def _send_email(self, payment_id):
        from apps.payments.tasks import send_payment_confirmation_email
        try:
            send_payment_confirmation_email.delay(payment_id)
        except Exception:
            send_payment_confirmation_email(payment_id)


class PaymentDetailView(generics.RetrieveAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Payment.objects.all()
        return Payment.objects.filter(client=user)


class InvoiceDownloadView(APIView):
    """Télécharge une facture PDF."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, invoice_number):
        try:
            invoice = Invoice.objects.select_related('payment__client').get(
                invoice_number=invoice_number
            )
        except Invoice.DoesNotExist:
            return Response({'error': 'Facture introuvable.'},
                            status=status.HTTP_404_NOT_FOUND)

        if request.user.role != 'admin' and invoice.payment.client != request.user:
            return Response({'error': 'Non autorisé.'},
                            status=status.HTTP_403_FORBIDDEN)

        # Si le PDF n'a pas encore été généré, on le génère à la volée
        if not invoice.pdf_file:
            from apps.payments.tasks import generate_invoice_pdf
            generate_invoice_pdf(invoice.id)
            invoice.refresh_from_db()

        if invoice.pdf_file:
            from django.http import FileResponse
            return FileResponse(
                invoice.pdf_file.open('rb'),
                content_type='application/pdf',
                as_attachment=True,
                filename=f"{invoice.invoice_number}.pdf",
            )
        return Response({'error': 'Facture PDF non disponible.'},
                        status=status.HTTP_404_NOT_FOUND)


class PaymentStatsView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        from django.db.models import Sum, Count
        from datetime import timedelta
        now = timezone.now()

        # Chiffre d'affaires des 12 derniers mois (pour le graphique du dashboard)
        monthly_data = []
        for i in range(11, -1, -1):
            month_start = (now.replace(day=1) - timedelta(days=i * 30)).replace(day=1)
            next_month = (month_start + timedelta(days=32)).replace(day=1)
            total = Payment.objects.filter(
                status='completed',
                paid_at__gte=month_start,
                paid_at__lt=next_month,
            ).aggregate(s=Sum('amount'))['s'] or 0
            monthly_data.append(float(total))

        return Response({
            'total_revenue': Payment.objects.filter(status='completed').aggregate(
                Sum('amount'))['amount__sum'] or 0,
            'monthly_revenue': Payment.objects.filter(
                status='completed', created_at__gte=now - timedelta(days=30)
            ).aggregate(Sum('amount'))['amount__sum'] or 0,
            'pending_payments': Payment.objects.filter(status='pending').count(),
            'monthly_data': monthly_data,
            'by_method': list(
                Payment.objects.filter(status='completed').values('method').annotate(
                    count=Count('id'), total=Sum('amount')
                )
            ),
        })
