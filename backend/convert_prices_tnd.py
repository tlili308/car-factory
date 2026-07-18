"""
Convertit les prix (qui étaient à des montants de type euros) en montants
tunisiens réalistes : facteur EUR→TND ≈ 3,4.
- Voitures : prix de vente + prix de location/jour
- Accessoires & pièces : prix
Garde anti-double-exécution : si les voitures dépassent déjà 100 000, on ne touche à rien.
Usage : python convert_prices_tnd.py
"""
import os, django
from decimal import Decimal, ROUND_HALF_UP
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'car_factory.settings.development')
django.setup()

from django.db.models import Max
from apps.cars.models import Car
from apps.accessories.models import Accessory
from apps.parts.models import SparePart

FACTOR = Decimal('3.4')

def rnd(value, step):
    """Arrondit value au multiple de step le plus proche."""
    if value is None:
        return None
    q = (Decimal(value) * FACTOR / Decimal(step)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
    return q * Decimal(step)

max_price = Car.objects.aggregate(m=Max('price'))['m'] or 0
if max_price and max_price >= 100000:
    print(f"  Déjà converti (prix max voiture = {max_price}). Aucune modification.")
    raise SystemExit

cars = 0
for c in Car.objects.all():
    c.price = rnd(c.price, 500)                                   # voiture : au 500 près
    if c.rental_price_per_day:
        c.rental_price_per_day = rnd(c.rental_price_per_day, 5)   # location : au 5 près
    c.save(update_fields=['price', 'rental_price_per_day'])
    cars += 1
print(f"  voitures converties : {cars}")

acc = 0
for a in Accessory.objects.all():
    a.price = rnd(a.price, 1)                                     # accessoire : au TND près
    a.save(update_fields=['price'])
    acc += 1
print(f"  accessoires convertis : {acc}")

prt = 0
for p in SparePart.objects.all():
    p.price = rnd(p.price, 1)                                     # pièce : au TND près
    p.save(update_fields=['price'])
    prt += 1
print(f"  pieces converties : {prt}")

sample = Car.objects.order_by('-price').first()
print(f"  exemple : {sample.brand.name} {sample.model.name} -> {sample.price} TND")
print("OK - prix convertis en TND realistes.")
