import secrets
import string

from django.conf import settings
from django.db import models


def generate_join_code():
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(6))


class Department(models.Model):
    name = models.CharField(max_length=120, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} — {self.name}"

    @classmethod
    def next_code(cls, exclude_pk=None):
        qs = cls.objects.all()
        if exclude_pk:
            qs = qs.exclude(pk=exclude_pk)
        max_n = 0
        for code in qs.values_list("code", flat=True):
            if code and str(code).isdigit():
                max_n = max(max_n, int(code))
        return str(max_n + 1)

    def save(self, *args, **kwargs):
        code = (self.code or "").strip()
        if not code:
            self.code = Department.next_code(exclude_pk=self.pk)
        else:
            if not code.isdigit():
                raise ValueError("Department code must be numeric.")
            self.code = str(int(code))
        super().save(*args, **kwargs)


class Subject(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True, default="")
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="subjects",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        unique_together = ("department", "name")

    def __str__(self):
        return f"{self.code} — {self.name}"

    @classmethod
    def next_code(cls, exclude_pk=None):
        qs = cls.objects.all()
        if exclude_pk:
            qs = qs.exclude(pk=exclude_pk)
        max_n = 0
        for code in qs.values_list("code", flat=True):
            if code and str(code).isdigit():
                max_n = max(max_n, int(code))
        return str(max_n + 1)

    def save(self, *args, **kwargs):
        code = (self.code or "").strip()
        if not code:
            self.code = Subject.next_code(exclude_pk=self.pk)
        else:
            if not code.isdigit():
                raise ValueError("Subject code must be numeric.")
            self.code = str(int(code))
        super().save(*args, **kwargs)


class Classroom(models.Model):
    class Category(models.TextChoices):
        CS = "cs", "Computer Science"
        IT = "it", "Information Technology"
        SE = "se", "Software Engineering"
        GENERAL = "general", "General"

    name = models.CharField(max_length=120)
    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="classes",
        null=True,
        blank=True,
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="classes",
        null=True,
        blank=True,
    )
    category = models.CharField(
        max_length=20, choices=Category.choices, default=Category.CS
    )
    join_code = models.CharField(max_length=8, unique=True, db_index=True)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="taught_classes",
    )
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    assignment_weight = models.PositiveSmallIntegerField(default=60)
    quiz_weight = models.PositiveSmallIntegerField(default=40)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        subject_name = self.subject.name if self.subject_id else "?"
        return f"{self.name} ({subject_name})"

    def save(self, *args, **kwargs):
        if self.subject_id and self.subject:
            self.department_id = self.subject.department_id
        if not self.join_code:
            code = generate_join_code()
            while Classroom.objects.filter(join_code=code).exists():
                code = generate_join_code()
            self.join_code = code
        super().save(*args, **kwargs)


class CourseSection(models.Model):
    classroom = models.ForeignKey(
        Classroom, on_delete=models.CASCADE, related_name="sections"
    )
    title = models.CharField(max_length=160)
    week_or_topic = models.CharField(max_length=80, blank=True, default="")
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.classroom.name}: {self.title}"


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "classroom")
        ordering = ["-joined_at"]

    def __str__(self):
        return f"{self.student} in {self.classroom}"
