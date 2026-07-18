from django.db import models
from decimal import Decimal
import uuid


def generate_order_number():
    return f"CF-{uuid.uuid4().hex[:8].upper()}"


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'En attente'
        CONFIRMED = 'confirmed', 'Confirmée'
        PROCESSING = 'processing', 'En traitement'
        SHIPPED = 'shipped', 'Expédiée'
        DELIVERED = 'delivered', 'Livrée'
        CANCELLED = 'cancelled', 'Annulée'
        REFUNDED = 'refunded', 'Remboursée'

    class OrderType(models.TextChoices):
        CAR_PURCHASE = 'car_purchase', 'Achat voiture'
        ACCESSORY = 'accessory', 'Accessoires'
        PARTS = 'parts', 'Pièces de rechange'
        MIXED = 'mixed', 'Mixte'

    order_number = models.CharField(max_length=20, unique=True, default=generate_order_number)
    client = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='orders')
    order_type = models.CharField(max_length=20, choices=OrderType.choices, default=OrderType.MIXED)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=20.0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # Shipping info
    shipping_address = models.TextField(blank=True)
    shipping_city = models.CharField(max_length=100, blank=True)
    shipping_postal_code = models.CharField(max_length=10, blank=True)
    shipping_country = models.CharField(max_length=100, default='Tunisie')
    tracking_number = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        verbose_name = 'Commande'
        verbose_name_plural = 'Commandes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['client']),
            models.Index(fields=['order_number']),
        ]

    def __str__(self):
        return f"Commande #{self.order_number}"

    def calculate_totals(self):
        # Tout est converti en Decimal : le défaut tax_rate (20.0) est un float
        # tant que l'objet n'a pas fait d'aller-retour en base — mélanger
        # Decimal et float lève une TypeError.
        self.subtotal = sum((item.line_total for item in self.items.all()), Decimal('0'))
        tax_rate = Decimal(str(self.tax_rate or 0))
        self.tax_amount = self.subtotal * (tax_rate / Decimal('100'))
        self.total = (self.subtotal + self.tax_amount
                      + Decimal(str(self.shipping_cost or 0))
                      - Decimal(str(self.discount_amount or 0)))
        return self.total


class OrderItem(models.Model):
    class ItemType(models.TextChoices):
        CAR = 'car', 'Voiture'
        ACCESSORY = 'accessory', 'Accessoire'
        PART = 'part', 'Pièce'

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    item_type = models.CharField(max_length=20, choices=ItemType.choices)
    car = models.ForeignKey('cars.Car', on_delete=models.SET_NULL, null=True, blank=True)
    accessory = models.ForeignKey('accessories.Accessory', on_delete=models.SET_NULL, null=True, blank=True)
    part = models.ForeignKey('parts.SparePart', on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'order_items'

    def save(self, *args, **kwargs):
        self.line_total = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} x{self.quantity}"


class Cart(models.Model):
    """Panier de l'utilisateur"""
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'carts'

    def __str__(self):
        return f"Panier de {self.user}"

    @property
    def total(self):
        return sum(item.line_total for item in self.cart_items.all())

    @property
    def items_count(self):
        return sum(item.quantity for item in self.cart_items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='cart_items')
    item_type = models.CharField(max_length=20, choices=OrderItem.ItemType.choices)
    car = models.ForeignKey('cars.Car', on_delete=models.CASCADE, null=True, blank=True)
    accessory = models.ForeignKey('accessories.Accessory', on_delete=models.CASCADE, null=True, blank=True)
    part = models.ForeignKey('parts.SparePart', on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'

    @property
    def unit_price(self):
        if self.item_type == 'car' and self.car:
            return self.car.price
        elif self.item_type == 'accessory' and self.accessory:
            return self.accessory.price
        elif self.item_type == 'part' and self.part:
            return self.part.price
        return 0

    @property
    def line_total(self):
        return self.unit_price * self.quantity
