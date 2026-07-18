from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.PartCategoryListView.as_view(), name='part-category-list'),
    path('', views.SparePartListView.as_view(), name='part-list'),
    path('create/', views.SparePartCreateView.as_view(), name='part-create'),
    path('<slug:slug>/', views.SparePartDetailView.as_view(), name='part-detail'),
    path('<int:pk>/manage/', views.SparePartManageView.as_view(), name='part-manage'),
]
