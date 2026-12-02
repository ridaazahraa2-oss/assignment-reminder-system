from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from classrooms.access import can_manage_class
from classrooms.models import Enrollment
from .models import (
    Assignment,
    AssignmentAttachment,
    AssignmentChangeLog,
    StudentAssignment,
    Submission,
    SubmissionFile,
)
from .serializers import (
    AssignmentSerializer,
    ChangeLogSerializer,
    StudentAssignmentSerializer,
    StudentAssignmentUpdateSerializer,
    SubmissionSerializer,
    TeacherStudentAssignmentManageSerializer,
)
from .services import estimate_hours, mark_overdue


def _attach_files(assignment, files):
    for f in files:
        AssignmentAttachment.objects.create(
            assignment=assignment,
            file=f,
            original_name=f.name,
            size=f.size,
        )


def _fan_out(assignment, priority=None, status_value=None):
    hours = estimate_hours(assignment)
    priority = priority or StudentAssignment.Priority.MEDIUM
    status_value = status_value or StudentAssignment.Status.ASSIGNED
    students = Enrollment.objects.filter(classroom=assignment.classroom).values_list(
        "student_id", flat=True
    )
    for student_id in students:
        StudentAssignment.objects.get_or_create(
            assignment=assignment,
            student_id=student_id,
            defaults={
                "estimated_hours": hours,
                "priority": priority,
                "status": status_value,
            },
        )


def _parse_create_defaults(request):
    """Read optional default_priority / default_status from create payload."""
    priority = (request.data.get("default_priority") or "").strip().lower() or None
    status_value = (request.data.get("default_status") or "").strip().lower() or None
    valid_priorities = {c[0] for c in StudentAssignment.Priority.choices}
    valid_statuses = {
        c[0]
        for c in StudentAssignment.Status.choices
        if c[0] != StudentAssignment.Status.OVERDUE
    }
    if priority and priority not in valid_priorities:
        return None, None, Response(
            {"error": f"Invalid default_priority. Choose from: {', '.join(sorted(valid_priorities))}."},
            status=400,
        )
    if status_value == StudentAssignment.Status.OVERDUE:
        return None, None, Response(
            {"error": "Overdue status is set automatically by the system."},
            status=400,
        )
    if status_value and status_value not in valid_statuses:
        return None, None, Response(
            {"error": f"Invalid default_status. Choose from: {', '.join(sorted(valid_statuses))}."},
            status=400,
        )
    return priority, status_value, None


def _annotate_teacher_qs(qs):
    return qs.annotate(
        student_count=Count("student_rows", distinct=True),
        completed_count=Count(
            "student_rows",
            filter=Q(student_rows__status=StudentAssignment.Status.COMPLETED),
        ),
        overdue_count=Count(
            "student_rows",
            filter=Q(student_rows__status=StudentAssignment.Status.OVERDUE),
        ),
        in_progress_count=Count(
            "student_rows",
            filter=Q(student_rows__status=StudentAssignment.Status.IN_PROGRESS),
        ),
    )


class TeacherAssignmentListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        qs = Assignment.objects.select_related("classroom")
        if not request.user.can_manage_all_classes():
            qs = qs.filter(classroom__teacher=request.user)
        qs = _annotate_teacher_qs(qs)
        classroom_id = request.query_params.get("classroom")
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        return Response(
            AssignmentSerializer(qs, many=True, context={"request": request}).data
        )

    def post(self, request):
        if not request.user.can_staff_classes():
            return Response({"error": "Only teachers can create assignments."}, status=403)
        priority, status_value, err = _parse_create_defaults(request)
        if err is not None:
            return err
        serializer = AssignmentSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        assignment = serializer.save(created_by=request.user)
        _attach_files(assignment, request.FILES.getlist("attachments"))
        AssignmentChangeLog.objects.create(
            assignment=assignment,
            assignment_title=assignment.title,
            changed_by=request.user,
            change_type=AssignmentChangeLog.ChangeType.CREATED,
            details="Assignment created.",
        )
        _fan_out(assignment, priority=priority, status_value=status_value)
        assignment = _annotate_teacher_qs(
            Assignment.objects.filter(pk=assignment.pk)
        ).get()
        return Response(
            AssignmentSerializer(assignment, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class TeacherAssignmentDetailView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def _obj(self, request, pk):
        try:
            assignment = Assignment.objects.select_related("classroom").get(pk=pk)
        except Assignment.DoesNotExist:
            return None
        if not can_manage_class(request.user, assignment.classroom):
            return None
        return assignment

    def get(self, request, pk):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        assignment = self._obj(request, pk)
        if not assignment:
            return Response({"error": "Assignment not found."}, status=404)
        assignment = _annotate_teacher_qs(Assignment.objects.filter(pk=pk)).get()
        data = AssignmentSerializer(assignment, context={"request": request}).data
        data["change_logs"] = ChangeLogSerializer(
            AssignmentChangeLog.objects.filter(assignment=assignment)[:20], many=True
        ).data
        rows = StudentAssignment.objects.filter(assignment=assignment).select_related(
            "student"
        ).prefetch_related("submissions__files")
        data["students"] = [
            {
                "id": row.id,
                "student_id": row.student_id,
                "name": row.student.name,
                "email": row.student.email,
                "priority": row.priority,
                "status": row.status,
                "effective_hours": row.effective_hours(),
                "latest_submission": SubmissionSerializer(
                    row.submissions.first(), context={"request": request}
                ).data
                if row.submissions.exists()
                else None,
            }
            for row in rows
        ]
        return Response(data)

    def patch(self, request, pk):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        assignment = self._obj(request, pk)
        if not assignment:
            return Response({"error": "Assignment not found."}, status=404)
        serializer = AssignmentSerializer(
            assignment, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        files = request.FILES.getlist("attachments")
        if files:
            existing = assignment.attachments.count()
            if existing + len(files) > 5:
                return Response(
                    {"error": "Maximum 5 attachments per assignment."}, status=400
                )
            _attach_files(assignment, files)
        AssignmentChangeLog.objects.create(
            assignment=assignment,
            assignment_title=assignment.title,
            changed_by=request.user,
            change_type=AssignmentChangeLog.ChangeType.UPDATED,
            details="Assignment updated.",
        )
        hours = estimate_hours(assignment)
        StudentAssignment.objects.filter(
            assignment=assignment, student_adjusted_hours__isnull=True
        ).update(estimated_hours=hours)
        assignment = _annotate_teacher_qs(Assignment.objects.filter(pk=pk)).get()
        return Response(AssignmentSerializer(assignment, context={"request": request}).data)

    def delete(self, request, pk):
        if not request.user.can_staff_classes():
            return Response({"error": "Teachers only."}, status=403)
        assignment = self._obj(request, pk)
        if not assignment:
            return Response({"error": "Assignment not found."}, status=404)
        AssignmentChangeLog.objects.create(
            assignment=None,
            assignment_title=assignment.title,
            changed_by=request.user,
            change_type=AssignmentChangeLog.ChangeType.DELETED,
            details="Assignment permanently deleted.",
        )
        assignment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SubmitAssignmentView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, pk):
        if not request.user.is_student():
            return Response({"error": "Students only."}, status=403)
        try:
            row = StudentAssignment.objects.select_related("assignment").get(
                pk=pk, student=request.user
            )
        except StudentAssignment.DoesNotExist:
            return Response({"error": "Assignment not found."}, status=404)
        files = request.FILES.getlist("files")
        if not files:
            return Response({"error": "Upload at least one file."}, status=400)
        for f in files:
            name = (getattr(f, "name", "") or "").lower()
            ctype = (getattr(f, "content_type", "") or "").lower()
            if not (name.endswith(".pdf") or "pdf" in ctype):
                return Response(
                    {"error": "Only PDF files are allowed."},
                    status=400,
                )
        now = timezone.now()
        if now > row.assignment.deadline:
            return Response({"error": "Late submissions are not allowed."}, status=400)
        submission = Submission.objects.create(
            student_assignment=row, is_late=False
        )
        for f in files:
            SubmissionFile.objects.create(
                submission=submission,
                file=f,
                original_name=f.name,
                size=f.size,
            )
        row.status = StudentAssignment.Status.SUBMITTED
        row.save(update_fields=["status", "updated_at"])
        return Response(
            StudentAssignmentSerializer(row, context={"request": request}).data,
            status=201,
        )


class GradeSubmissionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            row = StudentAssignment.objects.select_related(
                "assignment", "assignment__classroom"
            ).get(pk=pk)
        except StudentAssignment.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_manage_class(request.user, row.assignment.classroom):
            return Response({"error": "Forbidden."}, status=403)
        submission = row.submissions.first()
        if not submission:
            return Response({"error": "Student has not submitted yet."}, status=400)
        grade = request.data.get("grade")
        feedback = request.data.get("feedback", "")
        try:
            grade = float(grade)
        except (TypeError, ValueError):
            return Response({"error": "Grade must be a number."}, status=400)
        if grade < 0 or grade > row.assignment.max_score:
            return Response(
                {"error": f"Grade must be between 0 and {row.assignment.max_score}."},
                status=400,
            )
        submission.grade = grade
        submission.feedback = feedback
        submission.graded_by = request.user
        submission.graded_at = timezone.now()
        submission.save()
        row.status = StudentAssignment.Status.COMPLETED
        row.save(update_fields=["status", "updated_at"])
        return Response(SubmissionSerializer(submission, context={"request": request}).data)



class StudentAssignmentListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not request.user.is_student():
            return Response({"error": "Students only."}, status=403)
        mark_overdue()
        qs = StudentAssignment.objects.filter(student=request.user).select_related(
            "assignment", "assignment__classroom"
        )
        priority = request.query_params.get("priority")
        status_filter = request.query_params.get("status")
        subject = request.query_params.get("subject")
        classroom_id = request.query_params.get("classroom")
        ordering = request.query_params.get("ordering")
        if priority:
            qs = qs.filter(priority=priority)
        if status_filter:
            qs = qs.filter(status=status_filter)
        if subject:
            qs = qs.filter(assignment__classroom__subject__name__icontains=subject)
        if classroom_id:
            qs = qs.filter(assignment__classroom_id=classroom_id)
        if ordering == "priority":
            qs = qs.order_by(
                models_priority_order(),
                "assignment__deadline",
            )
        elif ordering == "-deadline":
            qs = qs.order_by("-assignment__deadline")
        elif ordering == "deadline":
            qs = qs.order_by("assignment__deadline")
        else:
            qs = qs.order_by(
                models_priority_order(),
                "assignment__deadline",
            )
        return Response(
            StudentAssignmentSerializer(qs, many=True, context={"request": request}).data
        )


def models_priority_order():
    from django.db.models import Case, IntegerField, Value, When

    return Case(
        When(priority=StudentAssignment.Priority.HIGH, then=Value(0)),
        When(priority=StudentAssignment.Priority.MEDIUM, then=Value(1)),
        default=Value(2),
        output_field=IntegerField(),
    )


class StudentAssignmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_obj(self, request, pk):
        try:
            return StudentAssignment.objects.select_related(
                "assignment", "assignment__classroom"
            ).get(pk=pk, student=request.user)
        except StudentAssignment.DoesNotExist:
            return None

    def get(self, request, pk):
        if not request.user.is_student():
            return Response({"error": "Students only."}, status=403)
        obj = self.get_obj(request, pk)
        if not obj:
            return Response({"error": "Assignment not found."}, status=404)
        return Response(
            StudentAssignmentSerializer(obj, context={"request": request}).data
        )

    def patch(self, request, pk):
        if not request.user.is_student():
            return Response({"error": "Students only."}, status=403)
        obj = self.get_obj(request, pk)
        if not obj:
            return Response({"error": "Assignment not found."}, status=404)
        if "priority" in request.data or "status" in request.data:
            return Response(
                {
                    "error": (
                        "Priority and status are set by your teacher. "
                        "You can only adjust your time estimate."
                    )
                },
                status=400,
            )
        serializer = StudentAssignmentUpdateSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if "student_adjusted_hours" in data:
            obj.student_adjusted_hours = data["student_adjusted_hours"]
        obj.save()
        return Response(
            StudentAssignmentSerializer(obj, context={"request": request}).data
        )


class TeacherStudentAssignmentManageView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            row = StudentAssignment.objects.select_related(
                "assignment", "assignment__classroom", "student"
            ).get(pk=pk)
        except StudentAssignment.DoesNotExist:
            return Response({"error": "Not found."}, status=404)
        if not can_manage_class(request.user, row.assignment.classroom):
            return Response({"error": "Forbidden."}, status=403)
        serializer = TeacherStudentAssignmentManageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if "priority" in data:
            row.priority = data["priority"]
        if "status" in data:
            row.status = data["status"]
        row.save()
        return Response(
            {
                "id": row.id,
                "student_id": row.student_id,
                "name": row.student.name,
                "email": row.student.email,
                "priority": row.priority,
                "status": row.status,
                "effective_hours": row.effective_hours(),
            }
        )


class DeleteAttachmentView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        try:
            attachment = AssignmentAttachment.objects.select_related(
                "assignment"
            ).get(pk=pk, assignment__created_by=request.user)
        except AssignmentAttachment.DoesNotExist:
            return Response({"error": "Attachment not found."}, status=404)
        attachment.delete()
        return Response(status=204)
