from rest_framework import generics, status, permissions, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.db.models import Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as dj_filters

from apps.accounts.permissions import IsAdminUser, IsEmployeeOrAdmin, IsClientUser
from .models import Car, CarBrand, CarModel, CarImage, Favorite
from .serializers import (
    CarListSerializer, CarDetailSerializer, CarBrandSerializer,
    CarModelSerializer, CarImageSerializer, FavoriteSerializer
)


class CarFilter(dj_filters.FilterSet):
    price_min = dj_filters.NumberFilter(field_name='price', lookup_expr='gte')
    price_max = dj_filters.NumberFilter(field_name='price', lookup_expr='lte')
    year_min = dj_filters.NumberFilter(field_name='year', lookup_expr='gte')
    year_max = dj_filters.NumberFilter(field_name='year', lookup_expr='lte')
    mileage_max = dj_filters.NumberFilter(field_name='mileage', lookup_expr='lte')

    class Meta:
        model = Car
        fields = ['brand', 'model', 'fuel_type', 'transmission', 'body_type',
                  'status', 'is_featured', 'is_for_rent', 'is_for_sale',
                  'price_min', 'price_max', 'year_min', 'year_max', 'mileage_max']


class CarListView(generics.ListAPIView):
    """Catalogue voitures avec filtres avancés"""
    permission_classes = [permissions.AllowAny]
    serializer_class = CarListSerializer
    filterset_class = CarFilter
    search_fields = ['brand__name', 'model__name', 'color', 'description']
    ordering_fields = ['price', 'year', 'mileage', 'created_at', 'views_count']
    ordering = ['-created_at']

    def get_queryset(self):
        # Pas d'annotation "average_rating" : le modèle Car expose déjà une
        # @property du même nom — l'annotation provoquait une AttributeError
        # ("property has no setter") qui cassait tout le catalogue.
        qs = Car.objects.select_related('brand', 'model').prefetch_related(
            'images', 'reviews'
        )

        # Le public/les clients ne voient que les voitures DISPONIBLES.
        # Le personnel (admin/employé) voit TOUT le parc pour la gestion
        # (vendues, en location, maintenance…), filtrable par statut.
        user = self.request.user
        is_staff = user.is_authenticated and getattr(user, 'role', None) in ('admin', 'employee')
        if not is_staff:
            qs = qs.filter(status=Car.Status.AVAILABLE)
            # Exclut les voitures déjà réservées sur la période demandée (location).
            start_date = self.request.query_params.get('start_date')
            end_date = self.request.query_params.get('end_date')
            if start_date and end_date:
                from apps.rentals.models import Rental
                booked_car_ids = Rental.objects.filter(
                    status__in=[Rental.Status.CONFIRMED, Rental.Status.ACTIVE],
                    start_date__lt=end_date,
                    end_date__gt=start_date,
                ).values_list('car_id', flat=True)
                qs = qs.exclude(id__in=booked_car_ids)

        return qs


class CarDetailView(generics.RetrieveAPIView):
    """Détail d'une voiture"""
    permission_classes = [permissions.AllowAny]
    serializer_class = CarDetailSerializer
    lookup_field = 'slug'

    def get_queryset(self):
        return Car.objects.select_related('brand', 'model').prefetch_related(
            'images', 'features', 'reviews'
        )

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Increment view counter
        Car.objects.filter(pk=instance.pk).update(views_count=instance.views_count + 1)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class CarCreateView(generics.CreateAPIView):
    """Créer une voiture (Admin)"""
    permission_classes = [IsAdminUser]
    serializer_class = CarDetailSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class CarUpdateView(generics.RetrieveUpdateDestroyAPIView):
    """Modifier/Supprimer une voiture (Admin)"""
    permission_classes = [IsAdminUser]
    serializer_class = CarDetailSerializer
    queryset = Car.objects.all()
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class CarImageUploadView(APIView):
    """Upload d'images pour une voiture"""
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, car_id):
        car = generics.get_object_or_404(Car, pk=car_id)
        images = request.FILES.getlist('images')
        is_main = request.data.get('is_main', 'false').lower() == 'true'
        created = []
        for i, image in enumerate(images):
            img = CarImage.objects.create(
                car=car,
                image=image,
                is_main=is_main and i == 0,
                order=car.images.count() + i
            )
            created.append(CarImageSerializer(img).data)
        return Response(created, status=status.HTTP_201_CREATED)

    def delete(self, request, car_id):
        image_id = request.data.get('image_id')
        CarImage.objects.filter(car_id=car_id, pk=image_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BrandListView(generics.ListCreateAPIView):
    queryset = CarBrand.objects.annotate(cars_count=Count('cars')).order_by('name')
    permission_classes = [permissions.AllowAny]
    serializer_class = CarBrandSerializer

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAdminUser()]
        return super().get_permissions()


class ModelListView(generics.ListCreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CarModelSerializer

    def get_queryset(self):
        qs = CarModel.objects.select_related('brand')
        brand_id = self.request.query_params.get('brand')
        if brand_id:
            qs = qs.filter(brand_id=brand_id)
        return qs

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAdminUser()]
        return super().get_permissions()


class FeaturedCarsView(generics.ListAPIView):
    """Voitures à la une"""
    permission_classes = [permissions.AllowAny]
    serializer_class = CarListSerializer
    pagination_class = None

    def get_queryset(self):
        return Car.objects.filter(
            is_featured=True, status=Car.Status.AVAILABLE
        ).select_related('brand', 'model').prefetch_related('images')[:8]


class ToggleFavoriteView(APIView):
    """Ajouter/Retirer des favoris — fonctionnalité client"""
    permission_classes = [IsClientUser]

    def post(self, request, car_id):
        car = generics.get_object_or_404(Car, pk=car_id)
        fav, created = Favorite.objects.get_or_create(user=request.user, car=car)
        if not created:
            fav.delete()
            return Response({'favorited': False, 'message': 'Retiré des favoris.'})
        return Response({'favorited': True, 'message': 'Ajouté aux favoris.'})


class FavoriteListView(generics.ListAPIView):
    """Liste des favoris de l'utilisateur — fonctionnalité client"""
    permission_classes = [IsClientUser]
    serializer_class = FavoriteSerializer
    pagination_class = None

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user).select_related('car__brand', 'car__model')


class CarStatsView(APIView):
    """Statistiques voitures (Admin)"""
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({
            'total': Car.objects.count(),
            'available': Car.objects.filter(status=Car.Status.AVAILABLE).count(),
            'sold': Car.objects.filter(status=Car.Status.SOLD).count(),
            'rented': Car.objects.filter(status=Car.Status.RENTAL).count(),
            'reserved': Car.objects.filter(status=Car.Status.RESERVED).count(),
            'maintenance': Car.objects.filter(status=Car.Status.MAINTENANCE).count(),
            'by_brand': list(
                Car.objects.values('brand__name').annotate(count=Count('id')).order_by('-count')[:10]
            ),
            'by_fuel': list(
                Car.objects.values('fuel_type').annotate(count=Count('id'))
            ),
        })
