from rest_framework import generics, permissions
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from apps.accounts.permissions import IsAdminUser
from .models import Accessory, AccessoryCategory
from .serializers import AccessorySerializer, AccessoryCategorySerializer


class AccessoryCategoryListView(generics.ListCreateAPIView):
    queryset = AccessoryCategory.objects.filter(parent=None).prefetch_related('children')
    serializer_class = AccessoryCategorySerializer

    def get_permissions(self):
        if self.request.method != 'GET':
            return [IsAdminUser()]
        return [permissions.AllowAny()]


class AccessoryListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = AccessorySerializer
    filterset_fields = ['category', 'is_active', 'brand']
    search_fields = ['name', 'description', 'brand', 'reference']
    ordering_fields = ['price', 'name', 'created_at', 'stock']
    ordering = ['name']

    def get_queryset(self):
        return Accessory.objects.filter(is_active=True).select_related('category')


class AccessoryDetailView(generics.RetrieveAPIView):
    queryset = Accessory.objects.select_related('category')
    serializer_class = AccessorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class AccessoryManageView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Accessory.objects.all()
    serializer_class = AccessorySerializer
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]


class AccessoryCreateView(generics.CreateAPIView):
    queryset = Accessory.objects.all()
    serializer_class = AccessorySerializer
    permission_classes = [IsAdminUser]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
