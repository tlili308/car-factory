from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.AccessoryCategoryListView.as_view(), name='accessory-category-list'),
    path('', views.AccessoryListView.as_view(), name='accessory-list'),
    path('create/', views.AccessoryCreateView.as_view(), name='accessory-create'),
    path('<slug:slug>/', views.AccessoryDetailView.as_view(), name='accessory-detail'),
    path('<int:pk>/manage/', views.AccessoryManageView.as_view(), name='accessory-manage'),
]
