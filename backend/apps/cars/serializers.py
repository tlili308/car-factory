from rest_framework import serializers
from .models import Car, CarBrand, CarModel, CarImage, CarFeature, Favorite


class CarBrandSerializer(serializers.ModelSerializer):
    cars_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = CarBrand
        fields = ['id', 'name', 'logo', 'country', 'cars_count']


class CarModelSerializer(serializers.ModelSerializer):
    brand_name = serializers.CharField(source='brand.name', read_only=True)

    class Meta:
        model = CarModel
        fields = ['id', 'brand', 'brand_name', 'name', 'year_start', 'year_end']


class CarImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarImage
        fields = ['id', 'image', 'caption', 'is_main', 'order']


class CarFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CarFeature
        fields = ['id', 'name', 'category']


class CarListSerializer(serializers.ModelSerializer):
    """Sérialiseur allégé pour les listes"""
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    model_name = serializers.CharField(source='model.name', read_only=True)
    main_image = CarImageSerializer(read_only=True)
    average_rating = serializers.FloatField(read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            'id', 'slug', 'brand_name', 'model_name', 'year', 'color',
            'price', 'rental_price_per_day', 'fuel_type', 'transmission',
            'body_type', 'mileage', 'power_hp', 'status', 'is_featured',
            'is_for_rent', 'is_for_sale', 'main_image', 'average_rating',
            'is_favorited', 'views_count',
        ]

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, car=obj).exists()
        return False


class CarDetailSerializer(serializers.ModelSerializer):
    """Sérialiseur complet pour le détail"""
    brand = CarBrandSerializer(read_only=True)
    model = CarModelSerializer(read_only=True)
    brand_id = serializers.PrimaryKeyRelatedField(
        queryset=CarBrand.objects.all(), source='brand', write_only=True
    )
    model_id = serializers.PrimaryKeyRelatedField(
        queryset=CarModel.objects.all(), source='model', write_only=True
    )
    images = CarImageSerializer(many=True, read_only=True)
    features = CarFeatureSerializer(many=True, read_only=True)
    average_rating = serializers.FloatField(read_only=True)
    reviews_count = serializers.IntegerField(source='reviews.count', read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            'id', 'slug', 'brand', 'model', 'brand_id', 'model_id',
            'year', 'color', 'mileage', 'price', 'rental_price_per_day',
            'fuel_type', 'transmission', 'body_type', 'engine_size',
            'power_hp', 'doors', 'seats', 'status', 'is_featured',
            'is_for_rent', 'is_for_sale', 'description', 'vin',
            'registration', 'images', 'features', 'average_rating',
            'reviews_count', 'is_favorited', 'views_count', 'created_at',
        ]
        read_only_fields = ['slug', 'views_count', 'created_at']

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Favorite.objects.filter(user=request.user, car=obj).exists()
        return False


class FavoriteSerializer(serializers.ModelSerializer):
    car = CarListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'car', 'created_at']
