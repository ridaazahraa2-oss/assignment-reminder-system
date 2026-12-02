from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer
from .services import generate_reminders


class NotificationListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Notification.objects.filter(
            user=request.user, channel=Notification.Channel.IN_APP
        )
        unread = qs.filter(is_read=False).count()
        return Response(
            {
                "unread_count": unread,
                "results": NotificationSerializer(qs[:100], many=True).data,
            }
        )


class NotificationMarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        updated = Notification.objects.filter(pk=pk, user=request.user).update(
            is_read=True
        )
        if not updated:
            return Response({"error": "Notification not found."}, status=404)
        return Response({"detail": "Marked as read."})


class NotificationMarkAllReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True
        )
        return Response({"detail": "All notifications marked as read."})


class RunRemindersView(APIView):
    """Viva/demo helper: generate reminders immediately without waiting for Celery."""

    permission_classes = [IsAuthenticated]

    def post(self, request):
        if not (request.user.is_staff or request.user.is_teacher_or_admin()):
            return Response({"error": "Teachers only."}, status=403)
        created = generate_reminders()
        return Response({"created": created})
