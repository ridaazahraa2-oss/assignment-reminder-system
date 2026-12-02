from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    assignment_title = serializers.CharField(
        source="assignment.title", read_only=True, default=""
    )

    class Meta:
        model = Notification
        fields = (
            "id",
            "title",
            "message",
            "severity",
            "channel",
            "is_read",
            "assignment",
            "assignment_title",
            "created_at",
        )
