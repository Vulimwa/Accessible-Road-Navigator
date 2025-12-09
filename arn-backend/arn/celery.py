import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'arn.settings')

app = Celery('arn')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
