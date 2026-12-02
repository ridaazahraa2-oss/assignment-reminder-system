from django.core.management.base import BaseCommand

from notifications.services import generate_reminders
from assignments.services import mark_overdue


class Command(BaseCommand):
    help = "Mark overdue assignments and generate deadline reminders (for viva/demo)."

    def handle(self, *args, **options):
        overdue = mark_overdue()
        created = generate_reminders()
        self.stdout.write(
            self.style.SUCCESS(
                f"Marked {overdue} overdue row(s). Created {created} reminder(s)."
            )
        )
