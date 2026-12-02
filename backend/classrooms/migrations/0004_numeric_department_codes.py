from django.db import migrations


def renumber_codes(apps, schema_editor):
    Department = apps.get_model("classrooms", "Department")
    # Two-phase update avoids unique collisions while swapping letter codes to digits.
    for i, dept in enumerate(Department.objects.order_by("id"), start=1):
        Department.objects.filter(pk=dept.pk).update(code=f"__tmp_{i}")
    for i, dept in enumerate(Department.objects.order_by("id"), start=1):
        Department.objects.filter(pk=dept.pk).update(code=str(i))


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("classrooms", "0003_department_and_classroom_fk"),
    ]

    operations = [
        migrations.RunPython(renumber_codes, noop),
    ]
