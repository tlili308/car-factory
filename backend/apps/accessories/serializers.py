from rest_framework import serializers
from .models import Accessory, AccessoryCategory


class AccessoryCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = AccessoryCategory
        fields = ['id', 'name', 'slug', 'description', 'image', 'parent']


class AccessorySerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Accessory
        fields = [
            'id', 'category', 'category_name', 'name', 'slug', 'description',
            'brand', 'reference', 'price', 'stock', 'min_stock', 'image',
            'is_active', 'weight_kg', 'is_low_stock', 'is_out_of_stock', 'created_at',
        ]
        read_only_fields = ['slug', 'created_at']
