# Car Factory 🚗

Plateforme automobile complète : vente, location, réparation, accessoires et pièces de rechange.

## Stack Technique

| Couche | Technologies |
|--------|-------------|
| **Backend** | Django 4.2, Django REST Framework, Python 3.11 |
| **Base de données** | PostgreSQL 16 |
| **Cache / File d'attente** | Redis 7 + Celery |
| **WebSocket** | Django Channels + Daphne |
| **Frontend** | HTML5, CSS3, JavaScript ES2022, Bootstrap 5 |
| **Auth** | JWT (SimpleJWT) |
| **Serveur** | Gunicorn + Nginx |
| **Containerisation** | Docker + Docker Compose |

## Modules

- **Vente de voitures** — catalogue, filtres, galerie, panier
- **Location** — réservation, calendrier, disponibilité temps réel
- **Réparation** — demande, suivi, assignation employé, historique statuts
- **Accessoires** — catalogue, stock, commandes
- **Pièces de rechange** — compatibilité véhicule, stock
- **Rendez-vous** — prise en ligne, rappels automatiques
- **Employés** — CRUD, spécialités, planning
- **Clients** — profils, historique, commandes
- **Paiements** — multi-méthodes, génération facture PDF
- **Notifications** — temps réel WebSocket + email

## Rôles Utilisateurs

| Rôle | Permissions |
|------|-------------|
| **Admin** | Accès total — dashboard, CRUD, statistiques, paiements |
| **Employé** | Rendez-vous, réparations, statuts, clients |
| **Client** | Achats, locations, réparations, rendez-vous, avis |

## Installation Rapide

### Prérequis
- Docker Desktop
- Git

### Lancement en 3 commandes

```bash
git clone https://github.com/votre-repo/car-factory.git
cd car-factory
cp .env.example .env   # Éditer les valeurs
docker-compose up --build
```

L'application sera disponible sur **http://localhost**

### Installation manuelle (développement)

```bash
# 1. Créer l'environnement virtuel
cd backend
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Configurer la base de données
# Créer une base PostgreSQL puis configurer .env

# 4. Migrations
python manage.py migrate --settings=car_factory.settings.development

# 5. Créer un superadmin
python manage.py createsuperuser --settings=car_factory.settings.development

# 6. Données de démonstration
python manage.py loaddata fixtures/demo_data.json --settings=car_factory.settings.development

# 7. Lancer le serveur
python manage.py runserver --settings=car_factory.settings.development
```

### Redis & Celery (tâches asynchrones)

```bash
# Terminal 2 — Redis
redis-server

# Terminal 3 — Celery worker
celery -A car_factory worker -l info

# Terminal 4 — Celery beat (tâches planifiées)
celery -A car_factory beat -l info
```

## Structure du Projet

```
car-factory/
├── backend/
│   ├── car_factory/            # Configuration Django
│   │   ├── settings/
│   │   │   ├── base.py         # Settings communs
│   │   │   ├── development.py  # Dev
│   │   │   └── production.py   # Prod
│   │   ├── urls.py             # URLs racine
│   │   ├── asgi.py             # WebSocket
│   │   └── celery.py           # Celery config
│   ├── apps/
│   │   ├── accounts/           # Utilisateurs & JWT
│   │   ├── cars/               # Catalogue voitures
│   │   ├── rentals/            # Location
│   │   ├── repairs/            # Réparation
│   │   ├── accessories/        # Accessoires
│   │   ├── parts/              # Pièces de rechange
│   │   ├── appointments/       # Rendez-vous
│   │   ├── employees/          # Employés
│   │   ├── orders/             # Commandes & panier
│   │   ├── payments/           # Paiements & factures
│   │   ├── notifications/      # Notifications WebSocket
│   │   └── reviews/            # Avis clients
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── templates/
│   │   ├── base.html           # Template de base
│   │   ├── client/             # Pages client
│   │   └── admin/              # Dashboard admin
│   └── static/
│       ├── css/main.css        # Styles principaux
│       ├── js/
│       │   ├── auth.js         # JWT, API helper, Cart
│       │   └── main.js         # Catalog, Charts, Dashboard
│       └── images/
├── nginx/
│   ├── nginx.conf
│   └── conf.d/default.conf
├── docs/
│   └── schema.sql              # Schéma PostgreSQL complet
├── docker-compose.yml
├── .env.example
└── README.md
```

## API REST — Endpoints principaux

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/auth/login/` | Connexion JWT |
| POST | `/api/v1/auth/register/` | Inscription |
| GET | `/api/v1/cars/` | Liste voitures (filtres, pagination) |
| GET | `/api/v1/cars/{slug}/` | Détail voiture |
| GET | `/api/v1/cars/featured/` | Voitures vedettes |
| POST | `/api/v1/rentals/` | Créer une location |
| GET | `/api/v1/rentals/calendar/{car_id}/` | Calendrier disponibilité |
| POST | `/api/v1/repairs/` | Demande de réparation |
| POST | `/api/v1/orders/cart/` | Ajouter au panier |
| POST | `/api/v1/orders/checkout/` | Valider commande |
| GET | `/api/v1/payments/stats/` | Stats paiements (admin) |
| GET | `/api/v1/notifications/` | Notifications utilisateur |
| `WS` | `/ws/notifications/` | Notifications temps réel |

Documentation interactive : **http://localhost:8000/api/docs/**

## Variables d'Environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `SECRET_KEY` | Clé secrète Django | ⚠️ À changer |
| `DEBUG` | Mode debug | `True` |
| `DB_*` | Config PostgreSQL | Voir `.env.example` |
| `REDIS_URL` | URL Redis | `redis://localhost:6379/1` |
| `EMAIL_*` | Config SMTP | Console backend |
| `STRIPE_*` | Paiement Stripe | Clés test |

## Commandes utiles

```bash
# Créer les migrations
python manage.py makemigrations

# Appliquer les migrations
python manage.py migrate

# Collecter les fichiers statiques
python manage.py collectstatic

# Shell Django
python manage.py shell_plus

# Tests
pytest

# Vider le cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"
```

## Sécurité

- Authentification JWT avec refresh token et blacklisting
- Protection CSRF sur toutes les mutations
- Rate limiting (100 req/h anonyme, 1000 req/h authentifié)
- Validation des entrées côté backend
- Headers de sécurité (XSS, CSRF, X-Frame-Options)
- Utilisateur non-root dans Docker
- Variables sensibles dans `.env` (jamais committé)

## Licence

MIT — Car Factory © 2025
