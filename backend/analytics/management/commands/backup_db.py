import shutil
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create a timestamped database backup (sqlite copy or dumpdata JSON)."

    def handle(self, *args, **options):
        backup_dir = Path(settings.BACKUP_DIR)
        backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        engine = settings.DATABASES["default"]["ENGINE"]
        if "sqlite" in engine:
            src = Path(settings.DATABASES["default"]["NAME"])
            dest = backup_dir / f"ars-{stamp}.sqlite3"
            shutil.copy2(src, dest)
            self.stdout.write(self.style.SUCCESS(f"SQLite backup written to {dest}"))
            return
        dest = backup_dir / f"ars-{stamp}.json"
        with dest.open("w", encoding="utf-8") as fh:
            call_command("dumpdata", "--natural-foreign", "--natural-primary", stdout=fh)
        self.stdout.write(self.style.SUCCESS(f"JSON backup written to {dest}"))
