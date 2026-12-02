from celery import shared_task

from .services import mark_overdue


@shared_task
def mark_overdue_assignments():
    return mark_overdue()
