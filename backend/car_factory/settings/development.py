from .base import *

DEBUG = True
INTERNAL_IPS = ['127.0.0.1']

# debug_toolbar optionnel — chargé seulement s'il est installé
try:
    import debug_toolbar  # noqa
    INSTALLED_APPS += ['debug_toolbar']
    MIDDLEWARE += ['debug_toolbar.middleware.DebugToolbarMiddleware']
except ImportError:
    pass

# Surcharge dev : InMemory + locmem (déjà la valeur par défaut sans Redis)
CHANNEL_LAYERS = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
