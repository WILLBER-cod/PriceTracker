import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_app.settings')

app = Celery('django_app')
app.config_from_object('django.settings', namespace='CELERY')
app.autodiscover_tasks()

app.conf.beat_schedule = {
    'parse-all-products-daily': {
        'task': 'tracker.tasks.parse_all_active_products',
        'schedule': crontab(hour=10, minute=0),
    },
}

app.conf.timezone = 'UTC'