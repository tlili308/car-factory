from celery import shared_task


@shared_task
def send_repair_status_notification(repair_id, new_status):
    from apps.repairs.models import Repair
    from .models import Notification
    try:
        repair = Repair.objects.select_related('client').get(pk=repair_id)
        status_labels = {
            'pending': 'En attente',
            'diagnosed': 'Diagnostiquée',
            'in_progress': 'En cours',
            'waiting_parts': 'En attente de pièces',
            'completed': 'Terminée',
            'delivered': 'Livrée',
            'cancelled': 'Annulée',
        }
        Notification.create_for_user(
            user=repair.client,
            notification_type='repair',
            title=f'Réparation #{repair.pk} mise à jour',
            message=f'Le statut de votre réparation est maintenant : {status_labels.get(new_status, new_status)}.',
            link=f'/mes-reparations/{repair.pk}/',
        )
    except Exception as e:
        print(f"Erreur notification réparation: {e}")


@shared_task
def send_appointment_reminder(appointment_id):
    from apps.appointments.models import Appointment
    from .models import Notification
    try:
        appt = Appointment.objects.select_related('client').get(pk=appointment_id)
        Notification.create_for_user(
            user=appt.client,
            notification_type='appointment',
            title='Rappel de rendez-vous',
            message=f'Vous avez un rendez-vous demain à {appt.start_time}.',
            link=f'/mes-rendez-vous/{appt.pk}/',
        )
        appt.reminder_sent = True
        appt.save(update_fields=['reminder_sent'])
    except Exception as e:
        print(f"Erreur rappel RDV: {e}")
