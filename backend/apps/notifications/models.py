from django.db import models


class Notification(models.Model):
    class Type(models.TextChoices):
        ORDER = 'order', 'Commande'
        PAYMENT = 'payment', 'Paiement'
        REPAIR = 'repair', 'Réparation'
        APPOINTMENT = 'appointment', 'Rendez-vous'
        RENTAL = 'rental', 'Location'
        SYSTEM = 'system', 'Système'
        PROMOTION = 'promotion', 'Promotion'

    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.SYSTEM)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        verbose_name = 'Notification'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
        ]

    def __str__(self):
        return f"{self.title} → {self.user}"

    @classmethod
    def create_for_user(cls, user, notification_type, title, message, link=''):
        notif = cls.objects.create(
            user=user,
            notification_type=notification_type,
            title=title,
            message=message,
            link=link,
        )
        # Push via WebSocket
        from channels.layers import get_channel_layer
        from asgiref.sync import async_to_sync
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f'notifications_{user.id}',
                {
                    'type': 'notification_message',
                    'notification': {
                        'id': notif.id,
                        'title': notif.title,
                        'message': notif.message,
                        'type': notif.notification_type,
                        'link': notif.link,
                    }
                }
            )
        except Exception:
            pass
        return notif
