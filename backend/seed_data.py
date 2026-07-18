"""
Car Factory — Script de données initiales
Lance avec : python manage.py shell < seed_data.py
"""
import os, sys, django, random
from datetime import date, timedelta, datetime
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'car_factory.settings.development')
django.setup()

from django.utils import timezone
from django.contrib.auth.hashers import make_password
from apps.accounts.models import User
from apps.cars.models import CarBrand, CarModel, Car, CarImage, CarFeature, Favorite
from apps.accessories.models import AccessoryCategory, Accessory
from apps.parts.models import PartCategory, SparePart
from apps.employees.models import Department, Employee
from apps.reviews.models import Review
from apps.rentals.models import Rental
from apps.repairs.models import RepairCategory, Repair
from apps.orders.models import Order, OrderItem
from apps.appointments.models import Appointment

print("\n" + "═"*60)
print("  CAR FACTORY — Chargement des données")
print("═"*60)

# ──────────────────────────────────────────────────────────────
# 1. VOITURES
# ──────────────────────────────────────────────────────────────
print("\n▶  Voitures...")

def brand(name): return CarBrand.objects.get(name=name)
def model(brand_name, model_name):
    b = CarBrand.objects.get(name=brand_name)
    return CarModel.objects.get(brand=b, name=model_name)

cars_data = [
    # (brand, model, year, color, mileage, price, rental_price, fuel, trans, body, power, doors, seats, status, featured, for_sale, for_rent, description)
    ("Renault", "Clio", 2023, "Blanc Nacré",    8000,  17900, 55,  "gasoline", "manual",    "hatchback",  100, 5, 5, "available", True,  True,  True,
     "Renault Clio 5e génération, finition Intens. Économique et agréable en ville. Équipée de la climatisation automatique, GPS, Apple CarPlay."),
    ("Peugeot", "308", 2022, "Gris Platinium",  22000, 24900, 75,  "diesel",   "automatic", "hatchback",  130, 5, 5, "available", True,  True,  True,
     "Peugeot 308 berline élégante avec i-Cockpit 3D. Moteur BlueHDi 130ch, boîte EAT8. Toit panoramique, Pack Drive Assist."),
    ("BMW", "Série 3", 2021, "Noir Métallisé",  35000, 42900, 110, "gasoline", "automatic", "sedan",      184, 4, 5, "available", True,  True,  True,
     "BMW 320i Sport Line. Intérieur cuir, suspension sport, cockpit digital. Idéale pour les longs trajets confortables."),
    ("Tesla", "Model 3", 2023, "Blanc Pur",      5000,  47900, 130, "electric", "automatic", "sedan",      283, 4, 5, "available", True,  True,  False,
     "Tesla Model 3 Grande Autonomie, 600 km d'autonomie. Autopilot, mise à jour OTA, 0-100 en 4,4s. La référence électrique."),
    ("Volkswagen", "Golf", 2022, "Bleu Atlantis", 18000, 28500, 80, "gasoline", "automatic", "hatchback",  150, 5, 5, "available", True,  True,  True,
     "Volkswagen Golf 8 Life 1.5 TSI eTSI. Mild hybrid, Digital Cockpit Pro, IQ.Drive, climatisation tri-zone."),
    ("Mercedes-Benz", "Classe C", 2022, "Argent Iridium", 15000, 52900, 120, "diesel", "automatic", "sedan", 200, 4, 5, "available", True, True, True,
     "Mercedes Classe C 220d Avantgarde. Nouvel intérieur MBUX avec grand écran vertical, sièges chauffants, aide au stationnement."),
    ("Audi", "Q5", 2021, "Rouge Matador",    28000, 49500, 115, "diesel",   "automatic", "suv",        204, 5, 5, "available", False, True,  True,
     "Audi Q5 40 TDI quattro S tronic. Traction intégrale, Virtual Cockpit, toits panoramiques, Matrix LED."),
    ("Toyota", "RAV4", 2023, "Vert Forêt",    6000,  39900, 100, "hybrid",   "automatic", "suv",        222, 5, 5, "available", False, True,  True,
     "Toyota RAV4 Hybride 222ch. Transmission intégrale i-AWD, faible consommation (5,5L/100km), Toyota Safety Sense."),
    ("Renault", "Megane", 2022, "Orange Valencia",20000, 22500, 65,  "gasoline", "manual",   "hatchback",  115, 5, 5, "available", False, True,  True,
     "Renault Mégane 5 Techno 1.2 TCe 130. Nouveau design, Google intégré, chargeur à induction, aide au maintien de voie."),
    ("Peugeot", "3008", 2023, "Gris Amazonite",  9000, 38900, 95,  "hybrid",   "automatic", "suv",        180, 5, 5, "available", False, True,  True,
     "Peugeot 3008 Hybrid 180ch. SUV premium français, i-Cockpit panoramique, pack drive assist plus, toit Pano."),
    ("Dacia", "Duster", 2023, "Vert Khaki",      3000, 19900, 60,  "gasoline", "manual",    "suv",        100, 5, 5, "available", False, True,  True,
     "Dacia Duster Journey 4x4. Le baroudeur accessible, robuste et polyvalent. Idéal pour la ville et les terrains difficiles."),
    ("Volkswagen", "Tiguan", 2021, "Blanc Argent", 31000, 36900, 90, "diesel",  "automatic", "suv",        150, 5, 7, "available", False, True,  True,
     "Volkswagen Tiguan R-Line 2.0 TDI 150ch. Version 7 places, IQ.Light Matrix, ACC, Park Assist Pro."),
    ("BMW", "X3", 2020, "Gris Cendre",       45000, 44900, 105, "diesel",   "automatic", "suv",        190, 5, 5, "available", False, True,  True,
     "BMW X3 xDrive20d M Sport. Traction intégrale, Pack Innovation, sièges sport M, Harman Kardon."),
    ("Kia", "Sportage", 2023, "Bleu Acier",     7000, 34900, 85,  "hybrid",   "automatic", "suv",        230, 5, 5, "available", False, True,  False,
     "Kia Sportage Hybrid+ 4x4. Design révolutionnaire, garantie 7 ans, 8\" écrans dual, Driver Attention Warning."),
    ("Hyundai", "Tucson", 2022, "Phantom Black", 14000, 36500, 88,  "hybrid",  "automatic", "suv",        230, 5, 5, "available", False, True,  True,
     "Hyundai Tucson Plug-in Hybrid 230ch. 62 km d'autonomie électrique, design paramétrique, blindspot monitor."),
    ("Citroën", "C5 X", 2023, "Blanc Banquise", 11000, 32900, 82,  "hybrid",  "automatic", "sedan",      225, 5, 5, "available", False, True,  False,
     "Citroën C5 X Hybrid 225ch. Le berline-SUV-break français. Suspension hydraulique, berline-break-SUV 3 en 1."),
    ("Audi", "A3", 2022, "Gris Nano",        19000, 32900, 78,  "gasoline", "automatic", "hatchback",  150, 5, 5, "available", False, True,  True,
     "Audi A3 Sportback 35 TFSI S tronic. Technologie OLED, MMI touch, Audi virtual cockpit plus, lane assist."),
    ("Ford", "Mustang", 2021, "Rouge Course",  25000, 54900, None,"gasoline", "automatic", "coupe",      450, 2, 4, "available", True,  True,  False,
     "Ford Mustang GT 5.0 V8 450ch. La muscle car iconique américaine. Écran 12\", son Mach 1, mode piste."),
    ("Toyota", "Yaris", 2023, "Turquoise Pearl",4000, 21900, 58,  "hybrid",  "automatic", "hatchback",  116, 5, 5, "available", False, True,  True,
     "Toyota Yaris Hybride 116ch. 5e génération, consommation record 3,5L/100km, zéro malus. Parfaite en ville."),
    ("Renault", "Captur", 2023, "Jaune Valencia", 5000, 26900, 70,  "hybrid",  "automatic", "suv",        145, 5, 5, "available", False, True,  True,
     "Renault Captur E-Tech Engineered 145ch. Plug-in hybrid, 65 km électrique, intérieur bicolore, Google intégré."),
    # Voitures disponibles pour location uniquement
    ("Mercedes-Benz", "GLE", 2022, "Noir Obsidien", 20000, 89900, 180, "diesel", "automatic", "suv",     330, 5, 7, "available", False, False, True,
     "Mercedes GLE 400d AMG Line. Le grand SUV premium. 7 places, Airmatic, sièges massants, système audio Burmester."),
    ("BMW", "Série 5", 2023, "Bleu Phytonic",  8000, 64900, 150, "diesel",   "automatic", "sedan",      286, 4, 5, "available", False, False, True,
     "BMW 530d berline executive. Driving Assistant Pro, laser light, sièges confort avec mémoire, Harman Kardon."),
    ("Tesla", "Model Y", 2023, "Gris Minéral",  4000, 54900, 140, "electric", "automatic", "suv",       299, 5, 7, "available", False, False, True,
     "Tesla Model Y Long Range 7 places. 533 km d'autonomie, 0-100 en 5s, autopilot, caméra 360°."),
    # Voitures vendues
    ("Peugeot", "208", 2021, "Rouge Elixir",  42000, 18900, None,"gasoline", "manual",    "hatchback",  100, 5, 5, "sold",      False, True,  False,
     "Peugeot 208 Allure 1.2 PureTech 100ch. Vendu à un client satisfait. Excellent état général."),
    ("Volkswagen", "Polo", 2020, "Gris Cocktail", 55000, 14500, None,"gasoline","manual",  "hatchback",  80,  5, 5, "sold",      False, True,  False,
     "Volkswagen Polo Confortline 1.0 TSI 80ch. Vendu. Parfait état, carnet entretien complet."),
]

created_cars = 0
for (bname, mname, year, color, mileage, price, rental_price,
     fuel, trans, body, power, doors, seats, status, featured,
     for_sale, for_rent, desc) in cars_data:
    try:
        b = CarBrand.objects.get(name=bname)
        m = CarModel.objects.get(brand=b, name=mname)
        car, created = Car.objects.get_or_create(
            brand=b, model=m, year=year, color=color,
            defaults=dict(
                mileage=mileage, price=price,
                rental_price_per_day=rental_price,
                fuel_type=fuel, transmission=trans,
                body_type=body, power_hp=power,
                doors=doors, seats=seats,
                status=status, is_featured=featured,
                is_for_sale=for_sale, is_for_rent=for_rent,
                description=desc,
            )
        )
        if created:
            created_cars += 1
    except (CarBrand.DoesNotExist, CarModel.DoesNotExist) as e:
        print(f"  ⚠ {bname} {mname}: {e}")

print(f"  ✓ {created_cars} voitures créées ({Car.objects.count()} total)")

# Équipements pour les voitures vedette
features_map = {
    "Climatisation automatique": "Confort",
    "GPS / Navigation": "Technologie",
    "Apple CarPlay / Android Auto": "Technologie",
    "Caméra de recul": "Sécurité",
    "Aide au stationnement": "Sécurité",
    "Régulateur de vitesse adaptatif": "Sécurité",
    "Sièges chauffants": "Confort",
    "Toit panoramique": "Confort",
    "Keyless Entry": "Confort",
    "Chargeur sans fil": "Technologie",
    "Jantes alliage 18\"": "Design",
    "Feux LED": "Design",
}
for car in Car.objects.filter(is_featured=True)[:5]:
    for feat_name, feat_cat in list(features_map.items())[:8]:
        CarFeature.objects.get_or_create(car=car, name=feat_name, defaults={'category': feat_cat})

# ──────────────────────────────────────────────────────────────
# 2. ACCESSOIRES
# ──────────────────────────────────────────────────────────────
print("\n▶  Accessoires...")

acc_cats = [
    ("Intérieur", "Tapis, housses, organiseurs et rangements pour l'habitacle"),
    ("Extérieur", "Bâches, pare-soleil, déflecteurs et protections de carrosserie"),
    ("Audio & Multimédia", "Autoradios, enceintes, caméras et systèmes de navigation"),
    ("Sécurité", "Triangles, gilets, éthylotests et équipements de sécurité"),
    ("Entretien", "Produits de nettoyage, polishes, aspirateurs et outils"),
    ("Confort", "Coussin lombaire, refroidisseur, chargeur, support téléphone"),
    ("Sport & Tuning", "Spoilers, jupes, volants sport, pédales aluminium"),
]
cat_objs = {}
for cname, cdesc in acc_cats:
    obj, _ = AccessoryCategory.objects.get_or_create(name=cname, defaults={'description': cdesc})
    cat_objs[cname] = obj

accessories_data = [
    # (category, name, brand, reference, price, stock, description)
    ("Intérieur",  "Tapis de sol premium caoutchouc universel",             "Norauto",  "ACC-001", 29.90,  85, "Jeu de 4 tapis universels en caoutchouc épais antidérapant. Découpe ajustable, bords relevés 1,5 cm pour retenir les liquides."),
    ("Intérieur",  "Housses de siège simili cuir noir",                     "AutoStyle","ACC-002", 59.90,  42, "Jeu complet de housses avant + arrière en simili cuir respirant. Montage en 10 min, compatible airbag latéral."),
    ("Intérieur",  "Organiseur de coffre pliable",                          "Nordvik",  "ACC-003", 24.90,  63, "Organiseur de coffre rigide, 3 compartiments, poignées robustes. Dimensions 40×30×25 cm, pliable à plat."),
    ("Intérieur",  "Housse volant cuir véritable beige",                    "Sparco",   "ACC-004", 34.90,  28, "Housse volant en cuir véritable perforé. Diamètre 37-39 cm, couture main, grip amélioré de 40%."),
    ("Intérieur",  "Pare-soleil avant réfléchissant XL",                    "CarSun",   "ACC-005", 14.90, 110, "Pare-soleil accordéon XL 145×75 cm. Réflexion jusqu'à 99% des UV. Protection tableau de bord, réduit la chaleur de 25°C."),
    ("Intérieur",  "Parfum voiture Black Opium rechargeable",               "Areon",    "ACC-006",  9.90, 200, "Désodorisant luxueux à suspendre. Fragrance Black Opium 50 ml, autonomie 30-45 jours."),
    ("Extérieur",  "Bâche voiture outdoor imperméable L",                   "AutoPro",  "ACC-007", 49.90,  35, "Bâche extérieure universelle taille L (450×175 cm). Protège pluie, UV, poussière, sève. Filets de fixation inclus."),
    ("Extérieur",  "Déflecteurs d'air fenêtres teintés universels",         "Heko",     "ACC-008", 39.90,  40, "Jeu de 4 déflecteurs teintés avec bande chromée. Fixation sans perçage, aération intérieur sans courants d'air."),
    ("Extérieur",  "Protège-pare-chocs arrière transparent 60×45 cm",       "3M",       "ACC-009", 19.90,  75, "Film de protection haute résistance auto-cicatrisant. Protège les rayures lors du chargement du coffre."),
    ("Extérieur",  "Antenne de toit courte 5 cm vissée",                    "Votex",    "ACC-010",  8.90, 150, "Antenne courte universelle à visser. Remplace l'antenne d'origine, format crayon sport. Compatible FM/DAB."),
    ("Audio & Multimédia", "Caméra de recul HD 170° Sony CMOS",            "Kenwood",  "ACC-011", 39.90,  55, "Caméra de recul 1080p, capteur Sony EXMOR, vision nocturne, IP68. Compatible tous autoradios avec entrée vidéo."),
    ("Audio & Multimédia", "Autoradio 2DIN Android 12 GPS 9\"",            "Pioneer",  "ACC-012",189.90,  18, "Autoradio double din Android 12, écran 9\" IPS, Carplay/Android Auto, GPS TomTom, DSP 32 bandes, 4×50W."),
    ("Audio & Multimédia", "Support téléphone grille d'aération magnétique","iOttie",   "ACC-013", 19.90, 120, "Support magnétique universel grille d'aération. Rotation 360°, charge rapide Qi 15W, 4 aimants N52."),
    ("Audio & Multimédia", "Chargeur rapide double USB voiture 36W QC3",    "Anker",    "ACC-014", 24.90,  90, "Chargeur allume-cigare double port USB-A + USB-C 36W. Quick Charge 3.0, Power IQ 3.0, protection surchauffe."),
    ("Sécurité",   "Kit sécurité NF : gilet + triangle + éthylotest",       "SécuRoute","ACC-015", 29.90, 200, "Kit conforme aux exigences légales. Gilet HV taille unique, triangle réfléchissant, éthylotest NF. Sac rangement."),
    ("Sécurité",   "Antivol direction Club époxy rouge",                    "Stoplock", "ACC-016", 44.90,  30, "Antivol de direction en acier trempé. Blocage du volant, 3 clés fournies, résistant au gel et découpe."),
    ("Sécurité",   "Dashcam 4K WiFi GPS parking mode",                      "Viofo",    "ACC-017", 99.90,  22, "Dashcam 4K 30fps, WiFi, GPS, mode parking 24h. Grand angle 160°, HDR, notification shock, application iOS/Android."),
    ("Entretien",  "Kit nettoyage intérieur pro 5 produits",                "Sonax",    "ACC-018", 39.90,  60, "Kit complet : nettoyant tableau de bord, vitres, cuir, plastiques et shampoing moquette. Lingettes microfibres x10."),
    ("Entretien",  "Aspirateur voiture 12V 120W filtre HEPA",               "Black+D",  "ACC-019", 49.90,  35, "Aspirateur à brancher sur allume-cigare. 120W, filtre HEPA, 1,2L, tuyau 1,5m, 5 embouts. Idéal résidus fins."),
    ("Entretien",  "Cire polish carnauba protection 6 mois",                "Turtle W", "ACC-020", 19.90,  80, "Cire carnauba premium. Protection 6 mois, effet hydrophobe, brillance miroir. Applicable à la main ou polisseuse."),
    ("Confort",    "Coussin lombaire mémoire de forme avec soutien dorsal",  "Comfylife","ACC-021", 34.90,  45, "Coussin ergonomique mémoire de forme avec sangles universelles. Soulage les douleurs lombaires sur longs trajets."),
    ("Confort",    "Refroidisseur/chauffeur tasse 12V",                      "Wagan",    "ACC-022", 29.90,  38, "Maintien vos boissons chauds (60°C) ou froids (10°C). Connexion allume-cigare, compatible mugs jusqu'à 9 cm."),
    ("Sport & Tuning", "Volant sport Sparco L505 cuir perforé 35cm",         "Sparco",   "ACC-023",149.90,  12, "Volant sport diamètre 350mm, jante cuir perforé, centre 3 branches, moyeu universel. Homologué course."),
    ("Sport & Tuning", "Pédales aluminium sport racing set 3 pièces",        "AutoPro",  "ACC-024", 39.90,  28, "Set pédales aluminium brossé anti-dérapant. Accélérateur, frein, embrayage. Fixation universelle sans perçage."),
]

created_acc = 0
for (cname, aname, abrand, aref, aprice, astock, adesc) in accessories_data:
    _, created = Accessory.objects.get_or_create(
        reference=aref,
        defaults=dict(
            category=cat_objs[cname],
            name=aname, brand=abrand,
            price=aprice, stock=astock,
            description=adesc, is_active=True,
            min_stock=5,
        )
    )
    if created:
        created_acc += 1

print(f"  ✓ {created_acc} accessoires créés ({Accessory.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 3. PIÈCES DÉTACHÉES
# ──────────────────────────────────────────────────────────────
print("\n▶  Pièces détachées...")

part_cats = [
    ("Filtres", "Filtres à huile, air, carburant, habitacle"),
    ("Freinage", "Plaquettes, disques, étriers, liquide de frein"),
    ("Moteur", "Courroie, bougies, soupapes, joint culasse"),
    ("Suspension", "Amortisseurs, rotules, bras, ressorts"),
    ("Électrique", "Batterie, alternateur, démarreur, capteurs"),
    ("Carrosserie", "Pare-chocs, ailes, capots, rétroviseurs"),
    ("Transmission", "Embrayage, boîte de vitesses, cardans"),
    ("Refroidissement", "Radiateur, thermostat, pompe à eau, vase"),
    ("Échappement", "Pot catalytique, silencieux, flexible"),
]
pcat_objs = {}
for cname, cdesc in part_cats:
    obj, _ = PartCategory.objects.get_or_create(name=cname, defaults={'description': cdesc})
    pcat_objs[cname] = obj

parts_data = [
    # (category, name, brand, reference, oem_ref, price, stock, description)
    ("Filtres",       "Filtre à huile Bosch P7 universel",            "Bosch",   "PRT-001", "0 451 103 371", 9.90,   120, "Filtre à huile haute performance. Membrane anti-retour, résistance 20 bars, interface ACEA C2/C3."),
    ("Filtres",       "Filtre à air Mahle LX 2097",                   "Mahle",   "PRT-002", "LX 2097",       14.90,   80, "Filtre à air haute filtration 99,9% des particules. Coton huilé lavable 50000 km. VW/Audi TDI."),
    ("Filtres",       "Filtre habitacle charbon actif 87mm",           "Mann",    "PRT-003", "CUK 27 023",    19.90,   65, "Filtre habitacle charbon actif. Retient pollens, bactéries, gaz d'échappement. Compatible 80% du parc européen."),
    ("Filtres",       "Filtre carburant essence injecteur",            "Bosch",   "PRT-004", "0 450 906 457", 24.90,   45, "Filtre carburant essence pour injection directe. Pression 10 bars, filetage M12×1,5."),
    ("Freinage",      "Plaquettes de frein avant Ferodo DS Performance","Ferodo",  "PRT-005", "FDS1424",       39.90,   55, "Plaquettes hautes performances avant. Composé DS carbone, friction progressive, clips anti-bruit inclus."),
    ("Freinage",      "Disques de frein ventilés avant Brembo",       "Brembo",  "PRT-006", "09.A465.11",    89.90,   30, "Disques ventilés avant, diamètre 280 mm. Anti-rouille UV, rainures radiantes, poids réduit -15%."),
    ("Freinage",      "Liquide de frein DOT5.1 Motul 500 ml",         "Motul",   "PRT-007", "MOT102718",     12.90,  100, "Liquide de frein synthétique DOT5.1. Point d'ébullition sec 270°C, mouillé 191°C. Idéal freinage intensif."),
    ("Freinage",      "Câble de frein à main gauche/droit universel",  "TRW",     "PRT-008", "GCH422",        18.90,   40, "Câble frein à main. Longueur totale 1480mm, gaine 1185mm. Universel avec adaptateurs inclus."),
    ("Moteur",        "Courroie de distribution Gates PowerGrip",      "Gates",   "PRT-009", "5723XS",        34.90,   25, "Courroie de distribution en kevlar. Longévité 120000 km, tolérance thermique -40°C/+120°C."),
    ("Moteur",        "Bougies NGK Iridium IX haute perf. x4",         "NGK",     "PRT-010", "BKR6EIX",       39.90,   60, "Jeu de 4 bougies iridium. Électrode fine 0,6mm, allumage optimal, durée 100000 km. Gain puissance +4%."),
    ("Moteur",        "Joint de culasse Elring 1,5mm universel",       "Elring",  "PRT-011", "218.380",       54.90,   18, "Joint de culasse multi-couche acier. Épaisseur 1,5mm, pression 120 bars, résistance 500°C."),
    ("Moteur",        "Huile moteur Castrol EDGE 5W-30 5L",            "Castrol", "PRT-012", "15665E",        42.90,   90, "Huile moteur synthétique ACEA C3. Titane FST technology, réduit frottements à haute charge -50%."),
    ("Suspension",    "Amortisseur avant Bilstein B4 standard",        "Bilstein","PRT-013", "22-267772",     89.90,   20, "Amortisseur monotube avant. Gaz sous pression, réponse instantanée, durée de vie 150000 km."),
    ("Suspension",    "Rotule de direction inférieure TRW",            "TRW",     "PRT-014", "JBJ712",        29.90,   35, "Rotule de direction inférieure. Corps acier forgé, joint caoutchouc EPDM, angle 30°. 3 ans garantie."),
    ("Suspension",    "Silent bloc bras avant gauche/droit",           "Meyle",   "PRT-015", "116 610 0008",  19.90,   50, "Silent bloc de bras triangulaire avant. Caoutchouc renforcé, résistance -40°C/+120°C, jeu nul."),
    ("Électrique",    "Batterie AGM Start-Stop 70Ah 760A",             "Varta",   "PRT-016", "E39",          129.90,   22, "Batterie AGM pour véhicules Start-Stop. 12V 70Ah 760A. Technologie absorbant mat, cycle profond x3."),
    ("Électrique",    "Alternateur Valeo TG15C077 rénové",             "Valeo",   "PRT-017", "TG15C077",     189.90,    8, "Alternateur rénovée 120A. Roulement céramique, diodes haute pression, garantie 2 ans."),
    ("Électrique",    "Capteur de pression des pneus TPMS 433MHz",     "Schrader","PRT-018", "EZ-sensor",     29.90,   40, "Capteur TPMS universel 433MHz programmable. Compatible >90% des véhicules, autonomie 10 ans."),
    ("Carrosserie",   "Rétroviseur extérieur chauffant gauche universel","AutoDir","PRT-019", "RG-4521-L",     49.90,   15, "Rétroviseur gauche chauffant avec dégivrage. Verre bleuté anti-éblouissement, coques disponibles."),
    ("Transmission",  "Kit embrayage complet Sachs 3 pièces",          "Sachs",   "PRT-020", "3000 951 770",  249.90,    6, "Kit embrayage complet : disque, mécanisme, butée hydraulique. OE équivalent, 150000 km garanti."),
    ("Refroidissement","Thermostat moteur Wahler 82°C",                "Wahler",  "PRT-021", "3.1035.82D",    14.90,   55, "Thermostat 82°C avec joint torique. Ouverture totale 96°C, laiton forgé, montage en 20 minutes."),
    ("Refroidissement","Liquide de refroidissement concentré OAT 1L",  "Motul",   "PRT-022", "MOT109108",     9.90,    80, "Liquide de refroidissement concentré OAT (Orange). Dilution 50/50 pour protection -36°C/+110°C."),
    ("Échappement",   "Pot d'échappement arrière inox sport 90mm",     "Asso",    "PRT-023", "17.007/A",     129.90,   10, "Silencieux inox sortie ronde 90mm. Sonorité sport discrète, 100% inox 316L, garantie à vie contre corrosion."),
]

created_parts = 0
for (cname, pname, pbrand, pref, poem, pprice, pstock, pdesc) in parts_data:
    _, created = SparePart.objects.get_or_create(
        reference=pref,
        defaults=dict(
            category=pcat_objs[cname],
            name=pname, brand=pbrand,
            oem_reference=poem,
            price=pprice, stock=pstock,
            description=pdesc, is_active=True,
        )
    )
    if created:
        created_parts += 1

print(f"  ✓ {created_parts} pièces créées ({SparePart.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 4. EMPLOYÉS
# ──────────────────────────────────────────────────────────────
print("\n▶  Employés...")

depts = {}
for dname in ["Vente", "Atelier Mécanique", "Atelier Électronique", "Administration", "Service Client"]:
    obj, _ = Department.objects.get_or_create(name=dname)
    depts[dname] = obj

employees_data = [
    ("julien.martin",  "julien.martin@car-factory.com",  "Julien",  "Martin",  "+21629111222", "Vente",              "salesperson", "EMP-001", date(2019, 3, 15), 3200),
    ("sophie.bernard", "sophie.bernard@car-factory.com", "Sophie",  "Bernard", "+21629222333", "Vente",              "advisor",     "EMP-002", date(2020, 6, 1),  2900),
    ("marc.dubois",    "marc.dubois@car-factory.com",    "Marc",    "Dubois",  "+21629333444", "Atelier Mécanique",  "mechanic",    "EMP-003", date(2018, 1, 10), 2700),
    ("laure.petit",    "laure.petit@car-factory.com",    "Laure",   "Petit",   "+21629444555", "Atelier Électronique","technician", "EMP-004", date(2021, 9, 1),  2850),
    ("thomas.leroy",   "thomas.leroy@car-factory.com",   "Thomas",  "Leroy",   "+21629555666", "Atelier Mécanique",  "mechanic",    "EMP-005", date(2017, 5, 20), 2750),
    ("claire.moreau",  "claire.moreau@car-factory.com",  "Claire",  "Moreau",  "+21629666777", "Administration",     "admin",       "EMP-006", date(2022, 2, 14), 2600),
]

created_emp = 0
for (uname, email, fname, lname, phone, dept, spec, emp_id, hire_date, salary) in employees_data:
    user, uc = User.objects.get_or_create(
        username=uname,
        defaults=dict(
            email=email, first_name=fname, last_name=lname,
            phone=phone, role='employee', is_active=True,
            password=make_password('Employe2024!'),
        )
    )
    if not Employee.objects.filter(employee_id=emp_id).exists():
        Employee.objects.create(
            user=user, department=depts[dept],
            specialty=spec, employee_id=emp_id,
            hire_date=hire_date, salary=salary,
            is_active=True,
            work_schedule={"lundi": "9h-18h", "mardi": "9h-18h", "mercredi": "9h-18h",
                          "jeudi": "9h-18h", "vendredi": "9h-17h", "samedi": "9h-12h"},
        )
        created_emp += 1

print(f"  ✓ {created_emp} employés créés ({Employee.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 5. CLIENTS
# ──────────────────────────────────────────────────────────────
print("\n▶  Clients...")

clients_data = [
    ("pierre.dupont",  "pierre.dupont@gmail.com",  "Pierre",  "Dupont",  "+21620123456", "12 Avenue Habib Bourguiba, Tunis",  "Tunis",   "1000"),
    ("marie.lambert",  "marie.lambert@gmail.com",  "Marie",   "Lambert", "+21621234567", "5 Rue de la Liberté, Sfax",         "Sfax",    "3000"),
    ("ahmed.bensaid",  "ahmed.bensaid@gmail.com",  "Ahmed",   "Bensaid", "+21622345678", "3 Avenue de la République, Sousse", "Sousse",  "4000"),
    ("celine.girard",  "celine.girard@gmail.com",  "Céline",  "Girard",  "+21623456789", "87 Rue Ibn Khaldoun, Ariana",       "Ariana",  "2080"),
    ("nicolas.simon",  "nicolas.simon@gmail.com",  "Nicolas", "Simon",   "+21624567890", "22 Avenue Farhat Hached, Nabeul",   "Nabeul",  "8000"),
    ("isabelle.henry", "isabelle.henry@gmail.com", "Isabelle","Henry",   "+21625678901", "14 Rue de Carthage, Bizerte",       "Bizerte", "7000"),
]

client_objs = []
created_clients = 0
for (uname, email, fname, lname, phone, addr, city, postal) in clients_data:
    user, uc = User.objects.get_or_create(
        username=uname,
        defaults=dict(
            email=email, first_name=fname, last_name=lname,
            phone=phone, role='client', is_active=True,
            address=addr, city=city, postal_code=postal,
            password=make_password('Client2024!'),
        )
    )
    client_objs.append(user)
    if uc:
        created_clients += 1

print(f"  ✓ {created_clients} clients créés ({User.objects.filter(role='client').count()} total)")

# ──────────────────────────────────────────────────────────────
# 6. CATÉGORIES RÉPARATIONS
# ──────────────────────────────────────────────────────────────
print("\n▶  Catégories réparations...")
repair_cats_data = [
    ("Vidange & Filtres",         65,  1.0),
    ("Freinage",                  120, 2.5),
    ("Distribution",              450, 5.0),
    ("Embrayage",                 550, 6.0),
    ("Suspension & Direction",    200, 3.0),
    ("Électronique & Diagnostic", 85,  1.0),
    ("Climatisation",             180, 2.5),
    ("Carrosserie",               300, 4.0),
    ("Pneumatiques",              50,  0.5),
    ("Révision complète",         300, 3.5),
]
rc_objs = {}
for (rcname, rcprice, rchours) in repair_cats_data:
    obj, _ = RepairCategory.objects.get_or_create(
        name=rcname,
        defaults={'base_price': rcprice, 'estimated_hours': rchours}
    )
    rc_objs[rcname] = obj
print(f"  ✓ {RepairCategory.objects.count()} catégories réparation")

# Mécanicien dédié par type de prestation
category_mechanics = {
    "Vidange & Filtres":         "marc.dubois",
    "Freinage":                  "thomas.leroy",
    "Distribution":              "marc.dubois",
    "Embrayage":                 "thomas.leroy",
    "Suspension & Direction":    "thomas.leroy",
    "Électronique & Diagnostic": "laure.petit",
    "Climatisation":             "laure.petit",
    "Carrosserie":               "marc.dubois",
    "Pneumatiques":              "thomas.leroy",
    "Révision complète":         "marc.dubois",
}
emp_by_username = {e.user.username: e for e in Employee.objects.select_related('user').all()}
for cat_name, username in category_mechanics.items():
    cat = rc_objs.get(cat_name)
    emp = emp_by_username.get(username)
    if cat and emp:
        cat.default_employee = emp
        cat.save(update_fields=['default_employee'])
print(f"  ✓ Mécaniciens dédiés assignés aux catégories")

# ──────────────────────────────────────────────────────────────
# 7. RÉPARATIONS EN COURS
# ──────────────────────────────────────────────────────────────
print("\n▶  Réparations...")
mechanic = Employee.objects.filter(specialty='mechanic').first()
tech = Employee.objects.filter(specialty='technician').first()

today = date.today()
repairs_data = [
    (client_objs[0], rc_objs["Freinage"],       "pending",     "normal", today-timedelta(1),   None,
     "Bruit de craquement lors du freinage. Plus prononcé à basse vitesse.",           None,    120, 200),
    (client_objs[1], rc_objs["Distribution"],   "in_progress", "high",   today-timedelta(3),   today+timedelta(2),
     "Courroie de distribution à changer. Véhicule Peugeot 308 180000 km.",           mechanic, 450, 680),
    (client_objs[2], rc_objs["Vidange & Filtres"],"completed",  "normal", today-timedelta(10),  today-timedelta(8),
     "Vidange + filtre huile + filtre habitacle. Complète avec rapport d'inspection.", mechanic, 65,  89),
    (client_objs[3], rc_objs["Électronique & Diagnostic"],"diagnosed","normal",today-timedelta(2),None,
     "Voyant moteur allumé. OBD-II : code P0171 mélange air/essence pauvre.",         tech,     85,  None),
    (client_objs[4], rc_objs["Climatisation"],  "waiting_parts","normal", today-timedelta(5),   today+timedelta(5),
     "Climatisation ne refroidit plus. Fuite de gaz R134a. En attente compresseur.",  tech,     180, None),
    (client_objs[5], rc_objs["Révision complète"],"completed",  "normal", today-timedelta(20),  today-timedelta(17),
     "Révision des 100000 km. Bougies, filtres, courroie accessoires, tous fluides.",  mechanic, 300, 490),
]

created_rep = 0
for (client, cat, status, priority, start, end, desc, employee, est_price, final_price) in repairs_data:
    if not Repair.objects.filter(client=client, category=cat, status=status).exists():
        Repair.objects.create(
            client=client, category=cat,
            status=status, priority=priority,
            start_date=start, end_date=end,
            description=desc,
            assigned_employee=employee,
            estimated_price=est_price,
            final_price=final_price,
            client_car_brand=random.choice(["Renault", "Peugeot", "Volkswagen", "Toyota"]),
            client_car_model=random.choice(["Clio", "308", "Golf", "Yaris"]),
            client_car_year=random.randint(2015, 2022),
            client_car_mileage=random.randint(30000, 180000),
            labor_rate=75,
        )
        created_rep += 1

print(f"  ✓ {created_rep} réparations créées ({Repair.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 8. LOCATIONS
# ──────────────────────────────────────────────────────────────
print("\n▶  Locations...")
rent_cars = list(Car.objects.filter(is_for_rent=True, status='available')[:6])

rentals_data = [
    (client_objs[0], 0, today-timedelta(5),  today-timedelta(2),  "completed", "Tunis — Avenue Habib Bourguiba", "Tunis — Avenue Habib Bourguiba"),
    (client_objs[1], 1, today-timedelta(1),  today+timedelta(3),  "active",    "Sfax — Centre-ville",           "Sfax — Centre-ville"),
    (client_objs[2], 2, today+timedelta(7),  today+timedelta(14), "confirmed", "Sousse — Centre",               "Sousse — Centre"),
    (client_objs[3], 3, today-timedelta(15), today-timedelta(10), "completed", "Ariana — Centre",               "Ariana — Centre"),
    (client_objs[4], 4, today+timedelta(2),  today+timedelta(5),  "confirmed", "Nabeul — Centre",               "Nabeul — Centre"),
]

created_ren = 0
for (client, car_idx, start, end, status, pickup, ret) in rentals_data:
    if car_idx < len(rent_cars):
        car = rent_cars[car_idx]
        daily = float(car.rental_price_per_day or 80)
        days = max((end - start).days, 1)
        total = daily * days
        if not Rental.objects.filter(client=client, car=car, start_date=start).exists():
            Rental.objects.create(
                client=client, car=car,
                start_date=start, end_date=end,
                daily_rate=daily, total_price=total,
                deposit=daily * 2,
                pickup_location=pickup,
                return_location=ret,
                status=status,
            )
            created_ren += 1

print(f"  ✓ {created_ren} locations créées ({Rental.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 9. AVIS CLIENTS
# ──────────────────────────────────────────────────────────────
print("\n▶  Avis clients...")
featured_cars = list(Car.objects.filter(is_featured=True)[:5])

reviews_data = [
    (client_objs[0], 0, 5, "Excellent véhicule !",
     "Voiture parfaite, très confortable et économique. Le vendeur a été très professionnel. Je recommande vivement."),
    (client_objs[1], 1, 4, "Très satisfaite",
     "Très belle voiture, finition premium. Petit bémol sur la consommation annoncée vs réelle, mais rien de rédhibitoire."),
    (client_objs[2], 2, 5, "La voiture de mes rêves",
     "BMW Série 3 impeccable. Dynamisme de conduite, intérieur luxueux, technologie avancée. Achat parfait !"),
    (client_objs[3], 3, 5, "Tesla, une révolution !",
     "Première voiture électrique et je suis conquise. Autonomie réelle fidèle aux annonces, recharge rapide. Superb !"),
    (client_objs[4], 0, 4, "Bonne expérience",
     "Service rapide, voiture bien préparée. Quelques petites rayures non mentionnées, mais le vendeur les a prises en charge."),
    (client_objs[5], 1, 5, "Parfait pour la famille",
     "308 spacieuse, confortable sur autoroute, GPS intuitif. Nos 3 enfants ont bien voyagé. Merci Car Factory !"),
]

created_rev = 0
for (client, car_idx, rating, title, comment) in reviews_data:
    if car_idx < len(featured_cars):
        car = featured_cars[car_idx]
        if not Review.objects.filter(client=client, car=car).exists():
            Review.objects.create(
                client=client, car=car,
                review_type='car', rating=rating,
                title=title, comment=comment,
                is_approved=True, is_featured=(rating == 5),
            )
            created_rev += 1

print(f"  ✓ {created_rev} avis créés ({Review.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 10. COMMANDES
# ──────────────────────────────────────────────────────────────
print("\n▶  Commandes...")

accs = list(Accessory.objects.all()[:5])
parts = list(SparePart.objects.all()[:5])
sale_cars = list(Car.objects.filter(is_for_sale=True, status='available')[:3])

orders_data = [
    (client_objs[0], "delivered", "12 Avenue Habib Bourguiba", "Tunis", "1000",
     [("accessory", accs, 0, 2), ("accessory", accs, 1, 1)]),
    (client_objs[1], "shipped", "5 Rue de la Liberté", "Sfax", "3000",
     [("part", parts, 0, 1), ("part", parts, 1, 2)]),
    (client_objs[2], "confirmed", "3 Avenue de la République", "Sousse", "4000",
     [("accessory", accs, 2, 1), ("part", parts, 2, 1)]),
    (client_objs[3], "pending", "87 Rue Ibn Khaldoun", "Ariana", "2080",
     [("accessory", accs, 3, 3)]),
]

created_ord = 0
for (client, status, addr, city, postal, items) in orders_data:
    order = Order.objects.create(
        client=client, status=status,
        shipping_address=addr, shipping_city=city,
        shipping_postal_code=postal,
    )
    total = Decimal(0)
    for (itype, lst, idx, qty) in items:
        if idx < len(lst):
            obj = lst[idx]
            price = Decimal(str(obj.price))
            name = obj.name
            oi_kwargs = dict(
                order=order, item_type=itype,
                name=name, quantity=qty,
                unit_price=price,
            )
            if itype == 'accessory':
                oi_kwargs['accessory'] = obj
            else:
                oi_kwargs['part'] = obj
            OrderItem.objects.create(**oi_kwargs)
            total += price * qty

    order.subtotal = total
    order.tax_amount = total * Decimal("0.20")
    order.shipping_cost = Decimal("5.90") if total < 50 else Decimal("0")
    order.total = order.subtotal + order.tax_amount + order.shipping_cost
    order.save()
    created_ord += 1

print(f"  ✓ {created_ord} commandes créées ({Order.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# 11. RENDEZ-VOUS
# ──────────────────────────────────────────────────────────────
print("\n▶  Rendez-vous...")

from datetime import time as dtime
appts_data = [
    (client_objs[0], "maintenance", today+timedelta(1), dtime(9, 0),  dtime(10, 0),  "confirmed", "Révision des 60 000 km — vidange + filtres + vérification générale."),
    (client_objs[1], "repair",      today+timedelta(2), dtime(10, 30),dtime(12, 30), "confirmed", "Remplacement plaquettes avant et disques arrière. Client à rappeler avant."),
    (client_objs[2], "inspection",  today+timedelta(3), dtime(14, 0), dtime(15, 0),  "pending",   "Inspection pré-achat d'un véhicule d'occasion. Rapport complet souhaité."),
    (client_objs[3], "test_drive",  today+timedelta(1), dtime(11, 0), dtime(11, 45), "confirmed", "Essai BMW Série 3 — client très intéressé, prévoir document de financement."),
    (client_objs[4], "maintenance", today-timedelta(2), dtime(9, 0),  dtime(10, 30), "completed", "Révision + remplacement filtres. Rapport d'inspection remis."),
    (client_objs[5], "repair",      today+timedelta(5), dtime(15, 30),dtime(17, 0),  "pending",   "Climatisation — recharge gaz R134a + test étanchéité."),
]

created_appt = 0
mechanic_emp = Employee.objects.filter(specialty='mechanic').first()
for (client, atype, adate, astart, aend, astatus, adesc) in appts_data:
    if not Appointment.objects.filter(client=client, date=adate, start_time=astart).exists():
        Appointment.objects.create(
            client=client,
            employee=mechanic_emp,
            appointment_type=atype,
            date=adate, start_time=astart, end_time=aend,
            status=astatus, description=adesc,
        )
        created_appt += 1

print(f"  ✓ {created_appt} rendez-vous créés ({Appointment.objects.count()} total)")

# ──────────────────────────────────────────────────────────────
# RÉSUMÉ
# ──────────────────────────────────────────────────────────────
print("\n" + "═"*60)
print("  RÉSUMÉ FINAL")
print("═"*60)
print(f"  🚗 Voitures      : {Car.objects.count():>4}")
print(f"  🛍️  Accessoires   : {Accessory.objects.count():>4}")
print(f"  ⚙️  Pièces        : {SparePart.objects.count():>4}")
print(f"  👨‍🔧 Employés       : {Employee.objects.count():>4}")
print(f"  👥 Clients        : {User.objects.filter(role='client').count():>4}")
print(f"  🔑 Locations      : {Rental.objects.count():>4}")
print(f"  🔧 Réparations    : {Repair.objects.count():>4}")
print(f"  📦 Commandes      : {Order.objects.count():>4}")
print(f"  ⭐ Avis           : {Review.objects.count():>4}")
print(f"  📅 Rendez-vous    : {Appointment.objects.count():>4}")
print("═"*60)
print("  ✅ Catalogue prêt ! Démarrez le serveur et testez.")
print("═"*60 + "\n")
