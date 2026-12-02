from django.db import migrations, models


def convert_admins(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    User.objects.filter(role="admin").exclude(email__iexact="admin@ars.edu").update(role="teacher")
    User.objects.filter(email__iexact="admin@ars.edu").delete()


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0004_user_registration_number"),
    ]

    operations = [
        migrations.RunPython(convert_admins, noop),
        migrations.AlterField(
            model_name="user",
            name="role",
            field=models.CharField(
                choices=[("student", "Student"), ("teacher", "Teacher")],
                max_length=20,
            ),
        ),
    ]
