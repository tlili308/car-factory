"""
URLs frontend — toutes les pages HTML servies par Django
"""
from django.urls import path
from django.views.generic import TemplateView

# NB : l'authentification se fait côté client (JWT en localStorage), donc la
# protection des pages d'espace (admin/employé) est assurée par JavaScript
# dans chaque template (redirection si le rôle ne correspond pas), et par
# l'API qui renvoie 403 sans le bon token. Pas de garde serveur ici.

urlpatterns = [
    # ── Public pages ──
    path('', TemplateView.as_view(template_name='client/home.html'), name='home'),
    path('voitures/', TemplateView.as_view(template_name='client/cars_catalog.html'), name='cars-catalog'),
    path('voitures/<slug:slug>/', TemplateView.as_view(template_name='client/car_detail.html'), name='car-detail-page'),
    path('location/', TemplateView.as_view(template_name='client/rental.html'), name='rental-page'),
    path('reparation/', TemplateView.as_view(template_name='client/repair.html'), name='repair-page'),
    path('accessoires/', TemplateView.as_view(template_name='client/accessories.html'), name='accessories-page'),
    path('pieces/', TemplateView.as_view(template_name='client/parts.html'), name='parts-page'),
    path('rendez-vous/', TemplateView.as_view(template_name='client/appointments.html'), name='appointments-page'),

    # ── Auth pages ──
    path('connexion/', TemplateView.as_view(template_name='client/login.html'), name='login-page'),
    path('inscription/', TemplateView.as_view(template_name='client/register.html'), name='register-page'),

    # ── Client account ──
    path('profil/', TemplateView.as_view(template_name='client/profile.html'), name='profile-page'),
    path('panier/', TemplateView.as_view(template_name='client/cart.html'), name='cart-page'),
    path('commande/', TemplateView.as_view(template_name='client/checkout.html'), name='checkout-page'),
    path('mes-commandes/', TemplateView.as_view(template_name='client/orders.html'), name='my-orders'),
    path('mes-commandes/<int:pk>/', TemplateView.as_view(template_name='client/order_detail.html'), name='my-order-detail'),
    path('mes-locations/', TemplateView.as_view(template_name='client/rentals.html'), name='my-rentals'),
    path('mes-locations/<int:pk>/', TemplateView.as_view(template_name='client/rental_detail.html'), name='my-rental-detail'),
    path('mes-reparations/', TemplateView.as_view(template_name='client/repairs.html'), name='my-repairs'),
    path('mes-reparations/<int:pk>/', TemplateView.as_view(template_name='client/repair_detail.html'), name='my-repair-detail'),
    path('mes-rendez-vous/', TemplateView.as_view(template_name='client/my_appointments.html'), name='my-appointments'),
    path('favoris/', TemplateView.as_view(template_name='client/favorites.html'), name='favorites-page'),

    # ── Espace employé ──
    path('espace-employe/', TemplateView.as_view(template_name='employee/dashboard.html'), name='employee-space'),

    # ── Admin dashboard ──
    path('dashboard/', TemplateView.as_view(template_name='admin/dashboard.html'), name='dashboard'),
    path('dashboard/ajouter/', TemplateView.as_view(template_name='admin/add_product.html'), name='admin-add-product'),
    path('dashboard/voitures/', TemplateView.as_view(template_name='admin/cars.html'), name='admin-cars'),
    path('dashboard/commandes/', TemplateView.as_view(template_name='admin/orders.html'), name='admin-orders'),
    path('dashboard/commandes/<int:pk>/', TemplateView.as_view(template_name='admin/order_detail.html'), name='admin-order-detail'),
    path('dashboard/paiements/', TemplateView.as_view(template_name='admin/payments.html'), name='admin-payments'),
    path('dashboard/locations/', TemplateView.as_view(template_name='admin/rentals.html'), name='admin-rentals'),
    path('dashboard/reparations/', TemplateView.as_view(template_name='admin/repairs.html'), name='admin-repairs'),
    path('dashboard/rendez-vous/', TemplateView.as_view(template_name='admin/appointments.html'), name='admin-appointments'),
    path('dashboard/accessoires/', TemplateView.as_view(template_name='admin/accessories.html'), name='admin-accessories'),
    path('dashboard/pieces/', TemplateView.as_view(template_name='admin/parts.html'), name='admin-parts'),
    path('dashboard/employes/', TemplateView.as_view(template_name='admin/employees.html'), name='admin-employees'),
    path('dashboard/clients/', TemplateView.as_view(template_name='admin/clients.html'), name='admin-clients'),
    path('dashboard/avis/', TemplateView.as_view(template_name='admin/reviews.html'), name='admin-reviews'),
]
