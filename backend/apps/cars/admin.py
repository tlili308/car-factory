from django.contrib import admin
from .models import Car, CarBrand, CarModel, CarImage, CarFeature, Favorite


class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 1


class CarFeatureInline(admin.TabularInline):
    model = CarFeature
    extra = 0


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['__str__', 'price', 'status', 'fuel_type', 'mileage', 'is_featured', 'created_at']
    list_filter = ['status', 'fuel_type', 'transmission', 'body_type', 'is_featured', 'brand']
    search_fields = ['brand__name', 'model__name', 'vin', 'registration']
    list_editable = ['status', 'is_featured']
    prepopulated_fields = {'slug': ('brand', 'year')}
    inlines = [CarImageInline, CarFeatureInline]
    ordering = ['-created_at']


@admin.register(CarBrand)
class CarBrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'country']
    search_fields = ['name']


admin.site.register(CarModel)
admin.site.register(Favorite)
