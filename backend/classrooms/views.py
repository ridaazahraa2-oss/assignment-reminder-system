from django.db.models import Count
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsStudent
from assignments.models import Assignment, StudentAssignment
from assignments.services import estimate_hours

from .access import can_manage_class, can_view_class, visible_classrooms
from .models import Classroom, CourseSection, Department, Enrollment, Subject
from .serializers import (
    ClassroomCreateSerializer,
    ClassroomSerializer,
    CourseSectionSerializer,
    DepartmentClassSerializer,
    DepartmentSerializer,
    EnrollStudentSerializer,
    EnrollmentSerializer,
    JoinClassSerializer,
    SubjectClassSerializer,
    SubjectSerializer,
)


def with_counts(qs):
    return qs.annotate(
        student_count=Count("enrollments", distinct=True),
        assignment_count=Count("assignments", distinct=True),
    )


def _fan_out_existing(classroom, student):
    for assignment in Assignment.objects.filter(classroom=classroom):
        StudentAssignment.objects.get_or_create(
            assignment=assignment,
            student=student,
            defaults={"estimated_hours": estimate_hours(assignment)},
        )


class ClassroomListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = visible_classrooms(request.user).distinct()
        qs = with_counts(qs).select_related("teacher", "department", "subject").prefetch_related("sections")
        return Response(ClassroomSerializer(qs, many=True).data)

    def post(self, request):
        if not request.user.can_staff_classes():
            return Response(
                {"error": "Only teachers can create classes."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = ClassroomCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        classroom = serializer.save(teacher=request.user)
        classroom = with_counts(
            Classroom.objects.filter(pk=classroom.pk)
        ).prefetch_related("sections").get()
        return Response(
            ClassroomSerializer(classroom).data, status=status.HTTP_201_CREATED
        )


class ClassroomDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, request, pk):
        try:
            classroom = with_counts(
                Classroom.objects.select_related("teacher", "department", "subject")
            ).prefetch_related("sections").get(pk=pk)
        except Classroom.DoesNotExist:
            return None
        if not can_view_class(request.user, classroom):
            return False
        return classroom

    def get(self, request, pk):
        classroom = self._get(request, pk)
        if classroom is None:
            return Response({"error": "Class not found."}, status=404)
        if classroom is False:
            return Response({"error": "You do not have access to this class."}, status=403)
        data = ClassroomSerializer(classroom).data
        data["students"] = EnrollmentSerializer(
            classroom.enrollments.select_related("student"), many=True
        ).data
        return Response(data)

    def patch(self, request, pk):
        classroom = self._get(request, pk)
        if classroom is None:
            return Response({"error": "Class not found."}, status=404)
        if classroom is False or not can_manage_class(request.user, classroom):
            return Response({"error": "You do not have access to this class."}, status=403)
        serializer = ClassroomSerializer(classroom, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        classroom = self._get(request, pk)
        if classroom is None:
            return Response({"error": "Class not found."}, status=404)
        if classroom is False or not can_manage_class(request.user, classroom):
            return Response({"error": "You do not have access to this class."}, status=403)
        classroom.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class JoinClassView(APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def post(self, request):
        serializer = JoinClassSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data["join_code"].strip().upper()
        try:
            classroom = Classroom.objects.get(join_code__iexact=code, is_archived=False)
        except Classroom.DoesNotExist:
            return Response({"error": "Invalid join code."}, status=404)
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user, classroom=classroom
        )
        if created:
            _fan_out_existing(classroom, request.user)
        classroom = with_counts(Classroom.objects.filter(pk=classroom.pk)).get()
        return Response(
            {
                "created": created,
                "classroom": ClassroomSerializer(classroom).data,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class LeaveClassView(APIView):
    permission_classes = [IsAuthenticated, IsStudent]

    def post(self, request, pk):
        deleted, _ = Enrollment.objects.filter(
            student=request.user, classroom_id=pk
        ).delete()
        if not deleted:
            return Response({"error": "You are not enrolled in this class."}, status=404)
        return Response({"detail": "Left the class."})


class EnrollStudentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            classroom = Classroom.objects.get(pk=pk)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Only the class teacher or an admin can enroll students."}, status=403)
        serializer = EnrollStudentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            student = User.objects.get(
                email__iexact=serializer.validated_data["email"],
                role=User.Role.STUDENT,
            )
        except User.DoesNotExist:
            return Response({"error": "No student exists with that email."}, status=404)
        enrollment, created = Enrollment.objects.get_or_create(
            student=student, classroom=classroom
        )
        if created:
            _fan_out_existing(classroom, student)
        return Response(
            {"created": created, "enrollment": EnrollmentSerializer(enrollment).data},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class SectionListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            classroom = Classroom.objects.get(pk=pk)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_view_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        return Response(CourseSectionSerializer(classroom.sections.all(), many=True).data)

    def post(self, request, pk):
        try:
            classroom = Classroom.objects.get(pk=pk)
        except Classroom.DoesNotExist:
            return Response({"error": "Class not found."}, status=404)
        if not can_manage_class(request.user, classroom):
            return Response({"error": "Forbidden."}, status=403)
        serializer = CourseSectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        section = serializer.save(classroom=classroom)
        return Response(CourseSectionSerializer(section).data, status=201)


class DepartmentListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Department.objects.all()
        if not request.user.can_manage_users():
            qs = qs.filter(is_active=True)
        qs = qs.annotate(class_count=Count("classes", distinct=True))
        q = request.query_params.get("q")
        if q:
            qs = qs.filter(models_q_dept(q))
        return Response(DepartmentSerializer(qs, many=True).data)

    def post(self, request):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = DepartmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dept = serializer.save()
        dept = Department.objects.annotate(
            class_count=Count("classes", distinct=True)
        ).get(pk=dept.pk)
        return Response(DepartmentSerializer(dept).data, status=status.HTTP_201_CREATED)


class DepartmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, pk):
        try:
            return Department.objects.annotate(
                class_count=Count("classes", distinct=True)
            ).get(pk=pk)
        except Department.DoesNotExist:
            return None

    def get(self, request, pk):
        dept = self._get(pk)
        if not dept:
            return Response({"error": "Department not found."}, status=404)
        if not dept.is_active and not request.user.can_manage_users():
            return Response({"error": "Department not found."}, status=404)
        data = DepartmentSerializer(dept).data
        classes = with_counts(
            Classroom.objects.filter(department=dept).select_related("teacher")
        )
        if not request.user.can_manage_all_classes():
            if request.user.is_teacher():
                classes = classes.filter(teacher=request.user)
            elif request.user.is_student():
                classes = classes.filter(enrollments__student=request.user).distinct()
            else:
                classes = classes.none()
        data["classes"] = DepartmentClassSerializer(classes, many=True).data
        return Response(data)

    def patch(self, request, pk):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        dept = self._get(pk)
        if not dept:
            return Response({"error": "Department not found."}, status=404)
        serializer = DepartmentSerializer(dept, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        dept = self._get(pk)
        return Response(DepartmentSerializer(dept).data)

    def delete(self, request, pk):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        dept = self._get(pk)
        if not dept:
            return Response({"error": "Department not found."}, status=404)
        if Classroom.objects.filter(department=dept).exists():
            return Response(
                {"error": "Cannot delete a department that still has classes."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Subject.objects.filter(department=dept).exists():
            return Response(
                {"error": "Cannot delete a department that still has subjects."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        dept.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


def models_q_dept(q):
    from django.db.models import Q

    return Q(name__icontains=q) | Q(code__icontains=q)


class SubjectListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Subject.objects.select_related("department")
        if not request.user.can_manage_users():
            qs = qs.filter(is_active=True)
        dept = request.query_params.get("department")
        if dept:
            qs = qs.filter(department_id=dept)
        qs = qs.annotate(class_count=Count("classes", distinct=True))
        q = request.query_params.get("q")
        if q:
            qs = qs.filter(models_q_dept(q))
        return Response(SubjectSerializer(qs, many=True).data)

    def post(self, request):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        serializer = SubjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        subject = serializer.save()
        subject = Subject.objects.select_related("department").annotate(
            class_count=Count("classes", distinct=True)
        ).get(pk=subject.pk)
        return Response(SubjectSerializer(subject).data, status=status.HTTP_201_CREATED)


class SubjectDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, pk):
        try:
            return Subject.objects.select_related("department").annotate(
                class_count=Count("classes", distinct=True)
            ).get(pk=pk)
        except Subject.DoesNotExist:
            return None

    def get(self, request, pk):
        subject = self._get(pk)
        if not subject:
            return Response({"error": "Subject not found."}, status=404)
        if not subject.is_active and not request.user.can_manage_users():
            return Response({"error": "Subject not found."}, status=404)
        data = SubjectSerializer(subject).data
        classes = with_counts(
            Classroom.objects.filter(subject=subject).select_related("teacher")
        )
        if not request.user.can_manage_all_classes():
            if request.user.is_teacher():
                classes = classes.filter(teacher=request.user)
            elif request.user.is_student():
                classes = classes.filter(enrollments__student=request.user).distinct()
            else:
                classes = classes.none()
        data["classes"] = SubjectClassSerializer(classes, many=True).data
        return Response(data)

    def patch(self, request, pk):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        subject = self._get(pk)
        if not subject:
            return Response({"error": "Subject not found."}, status=404)
        serializer = SubjectSerializer(subject, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        subject = self._get(pk)
        return Response(SubjectSerializer(subject).data)

    def delete(self, request, pk):
        if not request.user.can_manage_users():
            return Response({"error": "Forbidden."}, status=status.HTTP_403_FORBIDDEN)
        subject = self._get(pk)
        if not subject:
            return Response({"error": "Subject not found."}, status=404)
        if Classroom.objects.filter(subject=subject).exists():
            return Response(
                {"error": "Cannot delete a subject that still has classes."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        subject.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
