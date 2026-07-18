from rest_framework import serializers
from .models import Order, OrderItem, Cart, CartItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'item_type', 'car', 'accessory', 'part', 'name', 'quantity', 'unit_price', 'line_total']
        read_only_fields = ['line_total']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    client_name = serializers.CharField(source='client.get_full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'client', 'client_name', 'order_type',
            'status', 'status_display', 'subtotal', 'tax_rate', 'tax_amount',
            'shipping_cost', 'discount_amount', 'total',
            'shipping_address', 'shipping_city', 'shipping_postal_code', 'shipping_country',
            'tracking_number', 'notes', 'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['order_number', 'subtotal', 'tax_amount', 'total', 'created_at']


class CartItemSerializer(serializers.ModelSerializer):
    unit_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    line_total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    item_name = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'item_type', 'car', 'accessory', 'part', 'item_name', 'quantity', 'unit_price', 'line_total', 'added_at']

    def get_item_name(self, obj):
        if obj.item_type == 'car' and obj.car:
            return str(obj.car)
        elif obj.item_type == 'accessory' and obj.accessory:
            return obj.accessory.name
        elif obj.item_type == 'part' and obj.part:
            return obj.part.name
        return ''


class CartSerializer(serializers.ModelSerializer):
    cart_items = CartItemSerializer(many=True, read_only=True)
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    items_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'cart_items', 'total', 'items_count', 'updated_at']


class AddToCartSerializer(serializers.Serializer):
    item_type = serializers.ChoiceField(choices=OrderItem.ItemType.choices)
    item_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)

    def validate(self, attrs):
        """Vérifie que l'article existe réellement (évite une erreur 500
        sur clé étrangère invalide)."""
        item_type, item_id = attrs['item_type'], attrs['item_id']
        if item_type == 'car':
            from apps.cars.models import Car
            exists = Car.objects.filter(pk=item_id).exists()
        elif item_type == 'accessory':
            from apps.accessories.models import Accessory
            exists = Accessory.objects.filter(pk=item_id).exists()
        elif item_type == 'part':
            from apps.parts.models import SparePart
            exists = SparePart.objects.filter(pk=item_id).exists()
        else:
            exists = False
        if not exists:
            raise serializers.ValidationError(
                {'item_id': "Cet article n'existe pas ou n'est plus disponible."})
        return attrs


class CheckoutSerializer(serializers.Serializer):
    shipping_address = serializers.CharField()
    shipping_city = serializers.CharField()
    shipping_postal_code = serializers.CharField()
    shipping_country = serializers.CharField(default='France')
    notes = serializers.CharField(required=False, allow_blank=True)
