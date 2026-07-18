from django.db import models
from django.utils.text import slugify


class PartCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'part_categories'
        verbose_name = 'Catégorie de pièce'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class SparePart(models.Model):
    category = models.ForeignKey(PartCategory, on_delete=models.CASCADE, related_name='parts')
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    reference = models.CharField(max_length=100, unique=True)
    oem_reference = models.CharField(max_length=100, blank=True, help_text='Référence OEM constructeur')
    description = models.TextField(blank=True)
    brand = models.CharField(max_length=100, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    min_stock = models.PositiveIntegerField(default=3)
    image = models.ImageField(upload_to='parts/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'spare_parts'
        verbose_name = 'Pièce de rechange'
        verbose_name_plural = 'Pièces de rechange'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.name}-{self.reference}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.reference})"

    @property
    def is_low_stock(self):
        return self.stock <= self.min_stock


class PartCompatibility(models.Model):
    """Compatibilité pièce/véhicule"""
    part = models.ForeignKey(SparePart, on_delete=models.CASCADE, related_name='compatibilities')
    brand = models.ForeignKey('cars.CarBrand', on_delete=models.CASCADE)
    model = models.ForeignKey('cars.CarModel', on_delete=models.CASCADE, null=True, blank=True)
    year_from = models.PositiveIntegerField(null=True, blank=True)
    year_to = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'part_compatibilities'

    def __str__(self):
        return f"{self.part.name} → {self.brand.name} {self.model.name if self.model else ''}"
