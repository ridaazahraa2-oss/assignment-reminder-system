from celery import shared_task

from .services import generate_reminders as _generate


@shared_task
def generate_reminders():
    return _generate()
