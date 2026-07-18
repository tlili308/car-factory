"""
Tâches liées aux paiements.

Les fonctions sont décorées avec @shared_task : elles fonctionnent donc
avec Celery (.delay()) SI Celery/Redis tournent, mais restent aussi
directement appelables de façon synchrone — c'est ce qu'on utilise en
développement / démo pour ne dépendre d'aucun service externe.

La génération du PDF utilise reportlab (pur Python, aucune dépendance
système contrairement à WeasyPrint qui exige GTK sous Windows).
"""
from celery import shared_task


@shared_task
def generate_invoice_pdf(invoice_id):
    """Génère le PDF d'une facture et l'attache au champ pdf_file."""
    from .models import Invoice
    try:
        invoice = Invoice.objects.select_related(
            'payment__client', 'payment__order'
        ).get(pk=invoice_id)
    except Invoice.DoesNotExist:
        print(f"[facture] Invoice {invoice_id} introuvable")
        return

    try:
        import io
        from decimal import Decimal
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.pdfgen import canvas
        from django.core.files.base import ContentFile

        payment = invoice.payment
        client = payment.client
        order = payment.order

        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # ── En-tête ──
        pdf.setFillColor(colors.HexColor('#1E2761'))
        pdf.rect(0, height - 35 * mm, width, 35 * mm, fill=1, stroke=0)
        pdf.setFillColor(colors.white)
        pdf.setFont('Helvetica-Bold', 22)
        pdf.drawString(20 * mm, height - 22 * mm, 'CAR FACTORY')
        pdf.setFont('Helvetica', 10)
        pdf.drawString(20 * mm, height - 29 * mm, 'Plateforme automobile — Vente, location, réparation')

        # ── Bloc facture ──
        pdf.setFillColor(colors.black)
        pdf.setFont('Helvetica-Bold', 16)
        pdf.drawString(20 * mm, height - 50 * mm, f'FACTURE  {invoice.invoice_number}')
        pdf.setFont('Helvetica', 10)
        pdf.drawString(20 * mm, height - 57 * mm,
                       f"Date : {invoice.issued_at.strftime('%d/%m/%Y')}")
        pdf.drawString(20 * mm, height - 63 * mm,
                       f"Transaction : {payment.transaction_id}")

        # ── Client ──
        pdf.setFont('Helvetica-Bold', 11)
        pdf.drawString(20 * mm, height - 75 * mm, 'Facturé à :')
        pdf.setFont('Helvetica', 10)
        pdf.drawString(20 * mm, height - 81 * mm,
                       client.get_full_name() or client.username)
        pdf.drawString(20 * mm, height - 87 * mm, client.email or '')
        if getattr(client, 'address', ''):
            pdf.drawString(20 * mm, height - 93 * mm,
                           f"{client.address} {client.city} {client.postal_code}")

        # ── Détail des lignes ──
        y = height - 110 * mm
        pdf.setFillColor(colors.HexColor('#1E2761'))
        pdf.rect(20 * mm, y, width - 40 * mm, 8 * mm, fill=1, stroke=0)
        pdf.setFillColor(colors.white)
        pdf.setFont('Helvetica-Bold', 9)
        pdf.drawString(23 * mm, y + 2.5 * mm, 'Désignation')
        pdf.drawRightString(width - 60 * mm, y + 2.5 * mm, 'Qté')
        pdf.drawRightString(width - 23 * mm, y + 2.5 * mm, 'Montant')

        pdf.setFillColor(colors.black)
        pdf.setFont('Helvetica', 9)
        y -= 9 * mm
        if order:
            for item in order.items.all():
                pdf.drawString(23 * mm, y, item.name[:55])
                pdf.drawRightString(width - 60 * mm, y, str(item.quantity))
                pdf.drawRightString(width - 23 * mm, y, f"{item.line_total} TND")
                y -= 7 * mm
        else:
            pdf.drawString(23 * mm, y, 'Paiement Car Factory')
            pdf.drawRightString(width - 60 * mm, y, '1')
            pdf.drawRightString(width - 23 * mm, y, f"{payment.amount} TND")
            y -= 7 * mm

        # ── Total ──
        y -= 4 * mm
        pdf.setFont('Helvetica-Bold', 12)
        pdf.drawRightString(width - 60 * mm, y, 'TOTAL :')
        pdf.drawRightString(width - 23 * mm, y, f"{payment.amount} {payment.currency}")
        y -= 8 * mm
        pdf.setFont('Helvetica', 9)
        pdf.drawRightString(width - 23 * mm, y,
                            f"Méthode : {payment.get_method_display()}  —  Statut : {payment.get_status_display()}")

        # ── Pied de page ──
        pdf.setFont('Helvetica-Oblique', 8)
        pdf.setFillColor(colors.grey)
        pdf.drawCentredString(width / 2, 15 * mm,
                              'Car Factory — Merci de votre confiance. Document généré automatiquement.')

        pdf.showPage()
        pdf.save()
        buffer.seek(0)

        invoice.pdf_file.save(
            f"facture_{invoice.invoice_number}.pdf",
            ContentFile(buffer.read()),
            save=True,
        )
        print(f"[facture] PDF généré : {invoice.invoice_number}")
    except Exception as e:
        # On ne bloque jamais le paiement si le PDF échoue
        print(f"[facture] Erreur génération PDF : {e}")


@shared_task
def send_payment_confirmation_email(payment_id):
    """Envoie un email de confirmation de paiement (console backend en dev)."""
    from .models import Payment
    from django.core.mail import send_mail
    from django.conf import settings
    try:
        payment = Payment.objects.select_related('client').get(pk=payment_id)
        if not payment.client.email:
            return
        send_mail(
            subject='Confirmation de paiement - Car Factory',
            message=(f'Bonjour {payment.client.get_full_name()},\n\n'
                     f'Votre paiement de {payment.amount} {payment.currency} '
                     f'a bien été confirmé.\n\nMerci de votre confiance.\n'
                     f'L\'équipe Car Factory'),
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@car-factory.com'),
            recipient_list=[payment.client.email],
            fail_silently=True,
        )
    except Exception as e:
        print(f"[email] Erreur envoi : {e}")
