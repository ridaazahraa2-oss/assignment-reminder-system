from django.conf import settings
from django.db import models


class Material(models.Model):
    class Kind(models.TextChoices):
        FILE = "file", "File"
        LINK = "link", "Link"

    classroom = models.ForeignKey(
        "classrooms.Classroom", on_delete=models.CASCADE, related_name="materials"
    )
    section = models.ForeignKey(
        "classrooms.CourseSection",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="materials",
    )
    title = models.CharField(max_length=200)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.FILE)
    file = models.FileField(upload_to="materials/%Y/%m/", null=True, blank=True)
    url = models.URLField(blank=True)
    order = models.PositiveSmallIntegerField(default=1)
    download_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]


class MaterialDownload(models.Model):
    material = models.ForeignKey(
        Material, on_delete=models.CASCADE, related_name="downloads"
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    downloaded_at = models.DateTimeField(auto_now_add=True)
