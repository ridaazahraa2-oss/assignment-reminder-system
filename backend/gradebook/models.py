from django.conf import settings
from django.db import models


class GradeComment(models.Model):
    classroom = models.ForeignKey(
        "classrooms.Classroom", on_delete=models.CASCADE, related_name="grade_comments"
    )
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.TextField(blank=True)

    class Meta:
        unique_together = ("classroom", "student")
