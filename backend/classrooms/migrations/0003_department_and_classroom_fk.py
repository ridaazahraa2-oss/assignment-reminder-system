import re

from django.db import migrations, models
import django.db.models.deletion


KNOWN_CODES = {
    "computer science": "CS",
    "information technology": "IT",
    "software engineering": "SE",
}


def _code_from_name(name):
    key = (name or "").strip().lower()
    if key in KNOWN_CODES:
        return KNOWN_CODES[key]
    words = re.findall(r"[A-Za-z0-9]+", name or "")
    if not words:
        return "DEPT"
    if len(words) == 1:
        return words[0][:8].upper()
    return "".join(w[0] for w in words)[:8].upper()


def forwards(apps, schema_editor):
    Department = apps.get_model("classrooms", "Department")
    Classroom = apps.get_model("classrooms", "Classroom")

    cs, _ = Department.objects.get_or_create(
        code="CS",
        defaults={"name": "Computer Science", "description": "", "is_active": True},
    )
    if cs.name != "Computer Science":
        cs.name = "Computer Science"
        cs.save(update_fields=["name"])

    used_codes = set(Department.objects.values_list("code", flat=True))

    for raw in (
        Classroom.objects.exclude(department_name="")
        .exclude(department_name__isnull=True)
        .values_list("department_name", flat=True)
        .distinct()
    ):
        name = (raw or "").strip() or "Computer Science"
        existing = Department.objects.filter(name__iexact=name).first()
        if existing:
            dept = existing
        else:
            base = _code_from_name(name)
            code = base
            n = 2
            while code in used_codes:
                code = f"{base[:6]}{n}"
                n += 1
            used_codes.add(code)
            dept = Department.objects.create(
                name=name, code=code, description="", is_active=True
            )
        Classroom.objects.filter(department_name=raw).update(department_fk=dept.id)

    Classroom.objects.filter(department_fk__isnull=True).update(department_fk=cs.id)


def backwards(apps, schema_editor):
    Classroom = apps.get_model("classrooms", "Classroom")
    Department = apps.get_model("classrooms", "Department")
    for room in Classroom.objects.select_related("department_fk").all():
        name = room.department_fk.name if room.department_fk_id else "Computer Science"
        Classroom.objects.filter(pk=room.pk).update(department_name=name)


class Migration(migrations.Migration):

    dependencies = [
        ("classrooms", "0002_classroom_assignment_weight_classroom_category_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="Department",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("code", models.CharField(max_length=20, unique=True)),
                ("description", models.TextField(blank=True, default="")),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.RenameField(
            model_name="classroom",
            old_name="department",
            new_name="department_name",
        ),
        migrations.AddField(
            model_name="classroom",
            name="department_fk",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="classes",
                to="classrooms.department",
            ),
        ),
        migrations.RunPython(forwards, backwards),
        migrations.RemoveField(
            model_name="classroom",
            name="department_name",
        ),
        migrations.RenameField(
            model_name="classroom",
            old_name="department_fk",
            new_name="department",
        ),
    ]
