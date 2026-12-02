from django.contrib.auth.hashers import make_password
from django.db import migrations


def ensure_demo_admin(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    admin, _created = User.objects.get_or_create(
        email="admin@ars.edu",
        defaults={
            "name": "System Admin",
            "role": "admin",
            "is_staff": True,
            "is_superuser": True,
            "is_active": True,
            "password": make_password("Admin123!"),
        },
    )
    admin.name = admin.name or "System Admin"
    admin.role = "admin"
    admin.is_staff = True
    admin.is_superuser = True
    admin.is_active = True
    admin.password = make_password("Admin123!")
    admin.save()


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_user_avatar_alter_user_role"),
    ]

    operations = [
        migrations.RunPython(ensure_demo_admin, noop),
    ]
