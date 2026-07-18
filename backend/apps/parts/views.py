from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from apps.accounts.permissions import IsAdminUser
from .models import SparePart, PartCategory
from .serializers import SparePartSerializer, PartCategorySerializer


class PartCategoryListView(generics.ListCreateAPIView):
    queryset = PartCategory.objects.all()
    serializer_class = PartCategorySerializer

    def get_permissions(self):
        return [IsAdminUser()] if self.request.method != 'GET' else [permissions.AllowAny()]


class SparePartListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = SparePartSerializer
    filterset_fields = ['category', 'brand', 'is_active']
    search_fields = ['name', 'reference', 'oem_reference', 'description']
    ordering_fields = ['price', 'name', 'stock']

    def get_queryset(self):
        qs = SparePart.objects.filter(is_active=True).select_related('category').prefetch_related('compatibilities')
        # Filter by car compatibility
        car_brand = self.request.query_params.get('car_brand')
        car_model = self.request.query_params.get('car_model')
        if car_brand:
            qs = qs.filter(compatibilities__brand_id=car_brand)
        if car_model:
            qs = qs.filter(compatibilities__model_id=car_model)
        return qs.distinct()


class SparePartDetailView(generics.RetrieveAPIView):
    queryset = SparePart.objects.select_related('category').prefetch_related('compatibilities__brand', 'compatibilities__model')
    serializer_class = SparePartSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class SparePartManageView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SparePart.objects.all()
    serializer_class = SparePartSerializer
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class SparePartCreateView(generics.CreateAPIView):
    queryset = SparePart.objects.all()
    serializer_class = SparePartSerializer
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
