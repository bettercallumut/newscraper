from celery import Celery
from .config import REDIS_URL

# Create a Celery instance
# The first argument is the name of the current module, which is '__main__' when run directly.
# The broker argument specifies the URL of the message broker (Redis).
# The backend argument specifies the URL of the result backend (also Redis).
celery_app = Celery(
    'chronos_worker',
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=['chronos.tasks.scraping_tasks'] # Points to the module where tasks are defined
)

# Optional configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],  # Ignore other content
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)

# Setup Celery Beat schedule
# This runs the main scraping task every 15 minutes.
celery_app.conf.beat_schedule = {
    'scrape-every-15-minutes': {
        'task': 'chronos.tasks.scrape_and_analyze',
        'schedule': 900.0,  # 900 seconds = 15 minutes
    },
}

if __name__ == '__main__':
    celery_app.start()