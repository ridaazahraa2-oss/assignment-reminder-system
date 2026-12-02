from django.conf import settings
from django.core.mail import send_mail
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from classrooms.access import can_manage_class, can_view_class, scope_by_class_access
from classrooms.models import Classroom, Enrollment
from notifications.models import Notification
from .models import Announcement, DirectMessage, Forum, ForumPost, ForumTopic


class AnnouncementSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = Announcement
        fields = ("id", "classroom", "title", "body", "author_name", "created_at")
        read_only_fields = ("id", "author_name", "created_at")


class ForumPostSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)

    class Meta:
        model = ForumPost
        fields = ("id", "body", "author_name", "created_at")


class ForumTopicSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.name", read_only=True)
    posts = ForumPostSerializer(many=True, read_only=True)
    post_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = ForumTopic
        fields = ("id", "title", "author_name", "created_at", "posts", "post_count")


class DirectMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.name", read_only=True)
    recipient_name = serializers.CharField(source="recipient.name", read_only=True)

    class Meta:
        model = DirectMessage
        fields = (
            "id",
            "sender",
            "recipient",
            "sender_name",
            "recipient_name",
            "body",
            "is_read",
            "created_at",
        )
        read_only_fields = ("id", "sender", "sender_name", "recipient_name", "is_read", "created_at")


def notify(user, title, message, assignment=None):
    Notification.objects.create(
        user=user,
        assignment=assignment,
        title=title,
        message=message,
        severity=Notification.Severity.LOW,
        channel=Notification.Channel.IN_APP,
    )


class AnnouncementListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        classroom_id = request.query_params.get("classroom")
        qs = Announcement.objects.select_related("author", "classroom")
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        qs = scope_by_class_access(qs, request.user)
        return Response(AnnouncementSerializer(qs, many=True).data)

    def post(self, request):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        serializer = AnnouncementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        classroom = serializer.validated_data["classroom"]
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        announcement = serializer.save(author=request.user)
        students = User.objects.filter(enrollments__classroom=classroom)
        for student in students:
            notify(
                student,
                f"Announcement: {announcement.title}",
                announcement.body[:400],
            )
            if student.email_notifications:
                send_mail(
                    subject=f"[ARS] {announcement.title}",
                    message=announcement.body,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[student.email],
                    fail_silently=True,
                )
        return Response(AnnouncementSerializer(announcement).data, status=201)


class ForumTopicListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def _forum(self, classroom):
        forum, _ = Forum.objects.get_or_create(
            classroom=classroom, defaults={"title": f"{classroom.name} forum"}
        )
        return forum

    def get(self, request):
        classroom_id = request.query_params.get("classroom")
        if not classroom_id:
            return Response({"error": "classroom is required."}, status=400)
        try:
            classroom = Classroom.objects.get(pk=classroom_id)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_view_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        forum = self._forum(classroom)
        topics = forum.topics.select_related("author")
        data = []
        for t in topics:
            item = ForumTopicSerializer(t).data
            item["post_count"] = t.posts.count()
            item.pop("posts", None)
            data.append(item)
        return Response(data)

    def post(self, request):
        classroom_id = request.data.get("classroom")
        try:
            classroom = Classroom.objects.get(pk=classroom_id)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_view_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        title = (request.data.get("title") or "").strip()
        body = (request.data.get("body") or "").strip()
        if not title or not body:
            return Response({"error": "Title and body are required."}, status=400)
        forum = self._forum(classroom)
        topic = ForumTopic.objects.create(forum=forum, author=request.user, title=title)
        ForumPost.objects.create(topic=topic, author=request.user, body=body)
        return Response(ForumTopicSerializer(topic).data, status=201)


class ForumTopicDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            topic = ForumTopic.objects.select_related("forum__classroom", "author").prefetch_related("posts__author").get(pk=pk)
        except ForumTopic.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_view_class(request.user, topic.forum.classroom):
            return Response({"error": "Forbidden."}, status=403)
        return Response(ForumTopicSerializer(topic).data)

    def post(self, request, pk):
        try:
            topic = ForumTopic.objects.select_related("forum__classroom").get(pk=pk)
        except ForumTopic.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_view_class(request.user, topic.forum.classroom):
            return Response({"error": "Forbidden."}, status=403)
        body = (request.data.get("body") or "").strip()
        if not body:
            return Response({"error": "Body is required."}, status=400)
        ForumPost.objects.create(topic=topic, author=request.user, body=body)
        topic.refresh_from_db()
        return Response(ForumTopicSerializer(topic).data, status=201)


class MessageListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        other_id = request.query_params.get("user")
        qs = DirectMessage.objects.filter(
            models_q_user(request.user)
        ).select_related("sender", "recipient")
        if other_id:
            qs = qs.filter(
                models_q_pair(request.user.id, int(other_id))
            )
            qs.filter(recipient=request.user, is_read=False).update(is_read=True)
            return Response(DirectMessageSerializer(qs.order_by("created_at"), many=True).data)
        # conversation list
        seen = {}
        for msg in qs:
            other = msg.recipient_id if msg.sender_id == request.user.id else msg.sender_id
            if other not in seen:
                seen[other] = msg
        return Response(
            [
                {
                    **DirectMessageSerializer(m).data,
                    "other_id": m.recipient_id if m.sender_id == request.user.id else m.sender_id,
                    "other_name": m.recipient.name if m.sender_id == request.user.id else m.sender.name,
                    "unread": DirectMessage.objects.filter(
                        sender_id=m.recipient_id if m.sender_id == request.user.id else m.sender_id,
                        recipient=request.user,
                        is_read=False,
                    ).count(),
                }
                for m in seen.values()
            ]
        )

    def post(self, request):
        serializer = DirectMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        recipient = serializer.validated_data["recipient"]
        if recipient.id == request.user.id:
            return Response({"error": "Cannot message yourself."}, status=400)
        msg = serializer.save(sender=request.user)
        notify(recipient, f"Message from {request.user.name}", msg.body[:400])
        return Response(DirectMessageSerializer(msg).data, status=201)


def models_q_user(user):
    from django.db.models import Q

    return Q(sender=user) | Q(recipient=user)


def models_q_pair(a, b):
    from django.db.models import Q

    return (Q(sender_id=a, recipient_id=b) | Q(sender_id=b, recipient_id=a))
