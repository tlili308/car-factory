from django.db import models
import uuid


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        PROCESSING = 'processing', 'En traitement'
        COMPLETED = 'completed', 'Complété'
        FAILED = 'failed', 'Échoué'
        REFUNDED = 'refunded', 'Remboursé'
        CANCELLED = 'cancelled', 'Annulé'

    class Method(models.TextChoices):
        CARD = 'card', 'Carte bancaire'
        BANK_TRANSFER = 'bank_transfer', 'Virement bancaire'
        CASH = 'cash', 'Espèces'
        CHECK = 'check', 'Chèque'
        PAYPAL = 'paypal', 'PayPal'
        STRIPE = 'stripe', 'Stripe'

    transaction_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    rental = models.ForeignKey('rentals.Rental', on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='TND')
    method = models.CharField(max_length=20, choices=Method.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    gateway_reference = models.CharField(max_length=200, blank=True, help_text='Référence plateforme de paiement')
    gateway_response = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'payments'
        verbose_name = 'Paiement'
        verbose_name_plural = 'Paiements'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['client']),
            models.Index(fields=['transaction_id']),
        ]

    def __str__(self):
        return f"Paiement #{self.transaction_id} - {self.amount}TND"


class Invoice(models.Model):
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, related_name='invoice')
    invoice_number = models.CharField(max_length=20, unique=True)
    pdf_file = models.FileField(upload_to='invoices/', blank=True, null=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'invoices'
        verbose_name = 'Facture'

    def __str__(self):
        return f"Facture #{self.invoice_number}"

    def generate_invoice_number(self):
        from django.utils import timezone
        year = timezone.now().year
        last = Invoice.objects.filter(invoice_number__startswith=f"FAC-{year}").count()
        self.invoice_number = f"FAC-{year}-{last + 1:05d}"
