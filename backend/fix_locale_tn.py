"""
Aligne les données de démo existantes sur la Tunisie (TND) :
adresses/villes/codes postaux/téléphones tunisiens, pays = Tunisie,
adresses de livraison des commandes et lieux de location.
Idempotent. Usage : python fix_locale_tn.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'car_factory.settings.development')
django.setup()

from apps.accounts.models import User
from apps.orders.models import Order
from apps.rentals.models import Rental

CLIENTS = {
    'pierre.dupont':  ("12 Avenue Habib Bourguiba", "Tunis",   "1000", "+21620123456"),
    'marie.lambert':  ("5 Rue de la Liberté",       "Sfax",    "3000", "+21621234567"),
    'ahmed.bensaid':  ("3 Avenue de la République",  "Sousse",  "4000", "+21622345678"),
    'celine.girard':  ("87 Rue Ibn Khaldoun",        "Ariana",  "2080", "+21623456789"),
    'nicolas.simon':  ("22 Avenue Farhat Hached",    "Nabeul",  "8000", "+21624567890"),
    'isabelle.henry': ("14 Rue de Carthage",         "Bizerte", "7000", "+21625678901"),
}
EMP_PHONES = {
    'julien.martin': '+21629111222', 'sophie.bernard': '+21629222333',
    'marc.dubois': '+21629333444', 'laure.petit': '+21629444555',
    'thomas.leroy': '+21629555666', 'claire.moreau': '+21629666777',
}
RENTAL_LOC = {
    'Paris — Gare du Nord':    'Tunis — Avenue Habib Bourguiba',
    'Lyon — Part-Dieu':        'Sfax — Centre-ville',
    'Marseille — Vieux Port':  'Sousse — Centre',
    'Nantes — Gare':           'Ariana — Centre',
    'Bordeaux — Mériadeck':    'Nabeul — Centre',
}

n = 0
for uname, (addr, city, postal, phone) in CLIENTS.items():
    u = User.objects.filter(username=uname).first()
    if u:
        u.address, u.city, u.postal_code, u.phone, u.country = addr, city, postal, phone, 'Tunisie'
        u.save(); n += 1
for uname, phone in EMP_PHONES.items():
    u = User.objects.filter(username=uname).first()
    if u:
        u.phone, u.country = phone, 'Tunisie'
        u.save(); n += 1
User.objects.exclude(country='Tunisie').update(country='Tunisie')
print(f"  utilisateurs alignés : {n} (+ pays normalisé pour tous)")

oc = 0
for o in Order.objects.select_related('client'):
    c = o.client
    if c and c.city:
        o.shipping_address = c.address or o.shipping_address
        o.shipping_city = c.city
        o.shipping_postal_code = c.postal_code or o.shipping_postal_code
    o.shipping_country = 'Tunisie'
    o.save(update_fields=['shipping_address', 'shipping_city', 'shipping_postal_code', 'shipping_country'])
    oc += 1
print(f"  commandes (livraison TN) : {oc}")

rc = 0
for r in Rental.objects.all():
    new_p = RENTAL_LOC.get(r.pickup_location, r.pickup_location)
    new_r = RENTAL_LOC.get(r.return_location, r.return_location)
    if (new_p, new_r) != (r.pickup_location, r.return_location):
        r.pickup_location, r.return_location = new_p, new_r
        r.save(update_fields=['pickup_location', 'return_location']); rc += 1
print(f"  locations (lieux TN) : {rc}")
print("OK — données alignées sur la Tunisie 🇹🇳")
