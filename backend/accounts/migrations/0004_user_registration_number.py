from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0003_ensure_demo_admin"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="registration_number",
            field=models.CharField(blank=True, max_length=50, null=True, unique=True),
        ),
    ]
