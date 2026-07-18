import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'car_factory.settings.development')
app = Celery('car_factory')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
