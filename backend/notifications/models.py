from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Severity(models.TextChoices):
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"
        OVERDUE = "overdue", "Overdue"

    class Channel(models.TextChoices):
        IN_APP = "in_app", "In-app"
        EMAIL = "email", "Email"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )
    assignment = models.ForeignKey(
        "assignments.Assignment",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notifications",
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=Severity.choices)
    channel = models.CharField(max_length=10, choices=Channel.choices, default=Channel.IN_APP)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} {self.title}"


class ReminderLog(models.Model):
    student_assignment = models.ForeignKey(
        "assignments.StudentAssignment",
        on_delete=models.CASCADE,
        related_name="reminder_logs",
    )
    severity = models.CharField(max_length=10, choices=Notification.Severity.choices)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student_assignment", "severity")
