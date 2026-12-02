from django.db import migrations, models
import django.db.models.deletion


def forwards(apps, schema_editor):
    Department = apps.get_model("classrooms", "Department")
    Subject = apps.get_model("classrooms", "Subject")
    Classroom = apps.get_model("classrooms", "Classroom")

    cs = Department.objects.filter(code="1").first() or Department.objects.order_by("id").first()
    if not cs:
        cs = Department.objects.create(
            name="Computer Science", code="1", description="", is_active=True
        )

    next_code = 1
    existing = list(Subject.objects.values_list("code", flat=True))
    for c in existing:
        if str(c).isdigit():
            next_code = max(next_code, int(c) + 1)

    for room in Classroom.objects.all():
        name = (room.subject_name or "").strip() or "General"
        dept = room.department_id and Department.objects.filter(pk=room.department_id).first()
        if not dept:
            dept = cs
        subject = Subject.objects.filter(department=dept, name__iexact=name).first()
        if not subject:
            code = str(next_code)
            next_code += 1
            while Subject.objects.filter(code=code).exists():
                code = str(next_code)
                next_code += 1
            subject = Subject.objects.create(
                name=name,
                code=code,
                department=dept,
                description="",
                is_active=True,
            )
        Classroom.objects.filter(pk=room.pk).update(
            subject_fk=subject.id, department_id=dept.id
        )


def backwards(apps, schema_editor):
    Classroom = apps.get_model("classrooms", "Classroom")
    for room in Classroom.objects.select_related("subject_fk").all():
        name = room.subject_fk.name if room.subject_fk_id else "General"
        Classroom.objects.filter(pk=room.pk).update(subject_name=name)


class Migration(migrations.Migration):

    dependencies = [
        ("classrooms", "0004_numeric_department_codes"),
    ]

    operations = [
        migrations.CreateModel(
            name="Subject",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("code", models.CharField(max_length=20, unique=True)),
                ("description", models.TextField(blank=True, default="")),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "department",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="subjects",
                        to="classrooms.department",
                    ),
                ),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AlterUniqueTogether(
            name="subject",
            unique_together={("department", "name")},
        ),
        migrations.RenameField(
            model_name="classroom",
            old_name="subject",
            new_name="subject_name",
        ),
        migrations.AddField(
            model_name="classroom",
            name="subject_fk",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="classes",
                to="classrooms.subject",
            ),
        ),
        migrations.RunPython(forwards, backwards),
        migrations.RemoveField(
            model_name="classroom",
            name="subject_name",
        ),
        migrations.RenameField(
            model_name="classroom",
            old_name="subject_fk",
            new_name="subject",
        ),
    ]
