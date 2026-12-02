from django.conf import settings
from rest_framework import serializers

from .models import (
    Assignment,
    AssignmentAttachment,
    AssignmentChangeLog,
    StudentAssignment,
    Submission,
    SubmissionFile,
)
from .services import estimate_hours


class AttachmentSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = AssignmentAttachment
        fields = ("id", "original_name", "size", "url", "uploaded_at")

    def get_url(self, obj):
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(obj.file.url)
        return obj.file.url


class ChangeLogSerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source="changed_by.name", read_only=True, default="")

    class Meta:
        model = AssignmentChangeLog
        fields = ("id", "change_type", "details", "changed_by_name", "created_at")


class AssignmentSerializer(serializers.ModelSerializer):
    classroom_name = serializers.CharField(source="classroom.name", read_only=True)
    subject = serializers.CharField(source="classroom.subject.name", read_only=True, default="")
    attachments = AttachmentSerializer(many=True, read_only=True)
    estimated_hours = serializers.SerializerMethodField()
    student_count = serializers.IntegerField(read_only=True, default=0)
    completed_count = serializers.IntegerField(read_only=True, default=0)
    overdue_count = serializers.IntegerField(read_only=True, default=0)
    in_progress_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Assignment
        fields = (
            "id",
            "classroom",
            "classroom_name",
            "subject",
            "title",
            "description",
            "deadline",
            "teacher_suggested_hours",
            "max_score",
            "allow_late",
            "created_at",
            "updated_at",
            "attachments",
            "estimated_hours",
            "student_count",
            "completed_count",
            "overdue_count",
            "in_progress_count",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def get_estimated_hours(self, obj):
        return estimate_hours(obj)

    def validate_classroom(self, classroom):
        from classrooms.access import can_manage_class

        request = self.context["request"]
        if not can_manage_class(request.user, classroom):
            raise serializers.ValidationError("You can only assign work to classes you manage.")
        return classroom

    def validate(self, attrs):
        files = self.context["request"].FILES.getlist("attachments")
        if len(files) > settings.MAX_ATTACHMENTS:
            raise serializers.ValidationError(
                {"attachments": f"Maximum {settings.MAX_ATTACHMENTS} attachments allowed."}
            )
        for f in files:
            if f.size > settings.MAX_ATTACHMENT_BYTES:
                raise serializers.ValidationError(
                    {"attachments": f"{f.name} exceeds the 10MB limit."}
                )
        return attrs


class StudentAssignmentSerializer(serializers.ModelSerializer):
    assignment = AssignmentSerializer(read_only=True)
    effective_hours = serializers.SerializerMethodField()
    hours_remaining = serializers.SerializerMethodField()
    latest_submission = serializers.SerializerMethodField()

    class Meta:
        model = StudentAssignment
        fields = (
            "id",
            "assignment",
            "priority",
            "status",
            "estimated_hours",
            "student_adjusted_hours",
            "effective_hours",
            "hours_remaining",
            "updated_at",
            "latest_submission",
        )

    def get_effective_hours(self, obj):
        return obj.effective_hours()

    def get_hours_remaining(self, obj):
        from django.utils import timezone

        delta = obj.assignment.deadline - timezone.now()
        return round(delta.total_seconds() / 3600, 1)

    def get_latest_submission(self, obj):
        sub = obj.submissions.prefetch_related("files").first()
        if not sub:
            return None
        return SubmissionSerializer(sub, context=self.context).data


class SubmissionFileSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = SubmissionFile
        fields = ("id", "original_name", "size", "url")

    def get_url(self, obj):
        request = self.context.get("request")
        if request:
            return request.build_absolute_uri(obj.file.url)
        return obj.file.url


class SubmissionSerializer(serializers.ModelSerializer):
    files = SubmissionFileSerializer(many=True, read_only=True)

    class Meta:
        model = Submission
        fields = (
            "id",
            "submitted_at",
            "is_late",
            "grade",
            "feedback",
            "graded_at",
            "files",
        )


class StudentAssignmentUpdateSerializer(serializers.Serializer):
    """Student may only adjust estimate hours; priority/status are teacher-owned."""

    student_adjusted_hours = serializers.FloatField(
        required=False, allow_null=True, min_value=0.5
    )


class TeacherStudentAssignmentManageSerializer(serializers.Serializer):
    priority = serializers.ChoiceField(
        choices=StudentAssignment.Priority.choices, required=False
    )
    status = serializers.ChoiceField(
        choices=StudentAssignment.Status.choices, required=False
    )

    def validate_status(self, value):
        if value == StudentAssignment.Status.OVERDUE:
            raise serializers.ValidationError("Overdue is set automatically by the system.")
        return value

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Provide priority and/or status.")
        return attrs
