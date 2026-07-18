from django.urls import path
from . import views

# IMPORTANT : les routes "fixes" (create/, featured/, etc.) DOIVENT être déclarées
# AVANT la route générique '<slug:slug>/'. Sinon Django interprète "create" comme
# un slug de voiture et la route /cars/create/ devient inaccessible (bug corrigé).
urlpatterns = [
    path('', views.CarListView.as_view(), name='car-list'),
    path('create/', views.CarCreateView.as_view(), name='car-create'),
    path('featured/', views.FeaturedCarsView.as_view(), name='car-featured'),
    path('stats/', views.CarStatsView.as_view(), name='car-stats'),
    path('brands/', views.BrandListView.as_view(), name='brand-list'),
    path('models/', views.ModelListView.as_view(), name='model-list'),
    path('favorites/', views.FavoriteListView.as_view(), name='favorite-list'),
    # Routes avec identifiant numérique (avant le slug générique)
    path('<int:pk>/edit/', views.CarUpdateView.as_view(), name='car-update'),
    path('<int:car_id>/images/', views.CarImageUploadView.as_view(), name='car-images'),
    path('<int:car_id>/favorite/', views.ToggleFavoriteView.as_view(), name='toggle-favorite'),
    # Route générique slug — TOUJOURS en dernier
    path('<slug:slug>/', views.CarDetailView.as_view(), name='car-detail'),
]
