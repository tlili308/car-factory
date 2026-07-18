from rest_framework import serializers
from .models import SparePart, PartCategory, PartCompatibility


class PartCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PartCategory
        fields = ['id', 'name', 'slug', 'description']


class PartCompatibilitySerializer(serializers.ModelSerializer):
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    model_name = serializers.CharField(source='model.name', read_only=True)

    class Meta:
        model = PartCompatibility
        fields = ['id', 'brand', 'brand_name', 'model', 'model_name', 'year_from', 'year_to']


class SparePartSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    compatibilities = PartCompatibilitySerializer(many=True, read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = SparePart
        fields = [
            'id', 'category', 'category_name', 'name', 'slug', 'reference',
            'oem_reference', 'description', 'brand', 'price', 'stock', 'min_stock',
            'image', 'is_active', 'weight_kg', 'is_low_stock', 'compatibilities', 'created_at',
        ]
        read_only_fields = ['slug', 'created_at']
