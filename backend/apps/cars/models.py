from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify


class CarBrand(models.Model):
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to='brands/', blank=True, null=True)
    country = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'car_brands'
        verbose_name = 'Marque'
        ordering = ['name']

    def __str__(self):
        return self.name


class CarModel(models.Model):
    brand = models.ForeignKey(CarBrand, on_delete=models.CASCADE, related_name='models')
    name = models.CharField(max_length=100)
    year_start = models.PositiveIntegerField()
    year_end = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'car_models'
        verbose_name = 'Modèle'
        unique_together = ['brand', 'name']

    def __str__(self):
        return f"{self.brand.name} {self.name}"


class Car(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Disponible'
        SOLD = 'sold', 'Vendu'
        RESERVED = 'reserved', 'Réservé'
        RENTAL = 'rental', 'En location'
        MAINTENANCE = 'maintenance', 'En maintenance'

    class FuelType(models.TextChoices):
        GASOLINE = 'gasoline', 'Essence'
        DIESEL = 'diesel', 'Diesel'
        ELECTRIC = 'electric', 'Électrique'
        HYBRID = 'hybrid', 'Hybride'
        LPG = 'lpg', 'GPL'
        HYDROGEN = 'hydrogen', 'Hydrogène'

    class Transmission(models.TextChoices):
        MANUAL = 'manual', 'Manuelle'
        AUTOMATIC = 'automatic', 'Automatique'
        SEMI_AUTO = 'semi_auto', 'Semi-automatique'

    class BodyType(models.TextChoices):
        SEDAN = 'sedan', 'Berline'
        SUV = 'suv', 'SUV'
        COUPE = 'coupe', 'Coupé'
        CONVERTIBLE = 'convertible', 'Cabriolet'
        HATCHBACK = 'hatchback', 'Compacte'
        WAGON = 'wagon', 'Break'
        VAN = 'van', 'Fourgonnette'
        PICKUP = 'pickup', 'Pickup'

    brand = models.ForeignKey(CarBrand, on_delete=models.CASCADE, related_name='cars')
    model = models.ForeignKey(CarModel, on_delete=models.CASCADE, related_name='cars')
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    year = models.PositiveIntegerField()
    color = models.CharField(max_length=50)
    mileage = models.PositiveIntegerField(default=0, help_text='Kilométrage en km')
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    rental_price_per_day = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    fuel_type = models.CharField(max_length=20, choices=FuelType.choices)
    transmission = models.CharField(max_length=20, choices=Transmission.choices)
    body_type = models.CharField(max_length=20, choices=BodyType.choices)
    engine_size = models.CharField(max_length=20, blank=True, help_text='Ex: 2.0L')
    power_hp = models.PositiveIntegerField(null=True, blank=True, help_text='Puissance en CV')
    doors = models.PositiveIntegerField(default=4)
    seats = models.PositiveIntegerField(default=5)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    is_featured = models.BooleanField(default=False)
    is_for_rent = models.BooleanField(default=False)
    is_for_sale = models.BooleanField(default=True)
    description = models.TextField(blank=True)
    vin = models.CharField(max_length=17, unique=True, blank=True, null=True)
    registration = models.CharField(max_length=20, blank=True, help_text='Immatriculation')
    views_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cars'
        verbose_name = 'Voiture'
        verbose_name_plural = 'Voitures'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['brand', 'model']),
            models.Index(fields=['price']),
            models.Index(fields=['year']),
            models.Index(fields=['is_featured']),
        ]
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f"{self.brand.name}-{self.model.name}-{self.year}-{self.color}")
            slug = base_slug
            counter = 1
            while Car.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand.name} {self.model.name} ({self.year})"

    @property
    def main_image(self):
        img = self.images.filter(is_main=True).first()
        return img if img else self.images.first()

    @property
    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return sum(r.rating for r in reviews) / reviews.count()
        return 0


class CarImage(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='cars/')
    caption = models.CharField(max_length=200, blank=True)
    is_main = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'car_images'
        ordering = ['order', 'id']

    def __str__(self):
        return f"Image de {self.car}"


class CarFeature(models.Model):
    """Options et équipements d'une voiture"""
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='features')
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = 'car_features'

    def __str__(self):
        return f"{self.car} - {self.name}"


class Favorite(models.Model):
    """Voitures favorites des clients"""
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='favorites')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'favorites'
        unique_together = ['user', 'car']
