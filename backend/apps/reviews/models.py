from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Review(models.Model):
    class ReviewType(models.TextChoices):
        CAR = 'car', 'Voiture'
        SERVICE = 'service', 'Service'
        REPAIR = 'repair', 'Réparation'

    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reviews')
    car = models.ForeignKey('cars.Car', on_delete=models.CASCADE, related_name='reviews', null=True, blank=True)
    repair = models.ForeignKey('repairs.Repair', on_delete=models.CASCADE, related_name='reviews', null=True, blank=True)
    review_type = models.CharField(max_length=20, choices=ReviewType.choices, default=ReviewType.CAR)
    rating = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Note de 1 à 5'
    )
    title = models.CharField(max_length=200, blank=True)
    comment = models.TextField()
    is_approved = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reviews'
        verbose_name = 'Avis'
        verbose_name_plural = 'Avis'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['car', 'is_approved']),
            models.Index(fields=['client']),
        ]

    def __str__(self):
        return f"Avis de {self.client} - {self.rating}/5"
