from rest_framework import serializers

from accounts.models import User
from .models import Classroom, CourseSection, Department, Enrollment, Subject


class TeacherMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "name", "email")


class DepartmentMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "name", "code")


class SubjectMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ("id", "name", "code", "department_id")


class CourseSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseSection
        fields = ("id", "classroom", "title", "week_or_topic", "order")
        read_only_fields = ("id", "classroom")


class ClassroomSerializer(serializers.ModelSerializer):
    teacher = TeacherMiniSerializer(read_only=True)
    department = DepartmentMiniSerializer(read_only=True)
    subject = SubjectMiniSerializer(read_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        source="subject",
        queryset=Subject.objects.filter(is_active=True),
        write_only=True,
        required=False,
        allow_null=True,
    )
    student_count = serializers.IntegerField(read_only=True)
    assignment_count = serializers.IntegerField(read_only=True)
    sections = CourseSectionSerializer(many=True, read_only=True)

    class Meta:
        model = Classroom
        fields = (
            "id",
            "name",
            "subject",
            "subject_id",
            "department",
            "category",
            "join_code",
            "teacher",
            "start_date",
            "end_date",
            "assignment_weight",
            "quiz_weight",
            "is_archived",
            "created_at",
            "student_count",
            "assignment_count",
            "sections",
        )
        read_only_fields = ("id", "join_code", "teacher", "created_at", "department", "subject")

    def update(self, instance, validated_data):
        subject = validated_data.get("subject", instance.subject)
        if subject is not None:
            validated_data["department"] = subject.department
        return super().update(instance, validated_data)


class ClassroomCreateSerializer(serializers.ModelSerializer):
    teacher_id = serializers.IntegerField(required=False, write_only=True)
    subject_id = serializers.PrimaryKeyRelatedField(
        source="subject",
        queryset=Subject.objects.filter(is_active=True),
    )

    class Meta:
        model = Classroom
        fields = (
            "id",
            "name",
            "subject_id",
            "category",
            "start_date",
            "end_date",
            "assignment_weight",
            "quiz_weight",
            "teacher_id",
        )

    def create(self, validated_data):
        subject = validated_data["subject"]
        validated_data["department"] = subject.department
        return super().create(validated_data)


class DepartmentSerializer(serializers.ModelSerializer):
    class_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Department
        fields = (
            "id",
            "name",
            "code",
            "description",
            "is_active",
            "created_at",
            "class_count",
        )
        read_only_fields = ("id", "code", "created_at", "class_count")


class DepartmentClassSerializer(serializers.ModelSerializer):
    teacher = TeacherMiniSerializer(read_only=True)
    subject = SubjectMiniSerializer(read_only=True)
    student_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Classroom
        fields = ("id", "name", "subject", "teacher", "student_count", "is_archived")


class SubjectSerializer(serializers.ModelSerializer):
    department = DepartmentMiniSerializer(read_only=True)
    department_id = serializers.PrimaryKeyRelatedField(
        source="department",
        queryset=Department.objects.filter(is_active=True),
        write_only=True,
        required=False,
    )
    class_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Subject
        fields = (
            "id",
            "name",
            "code",
            "description",
            "department",
            "department_id",
            "is_active",
            "created_at",
            "class_count",
        )
        read_only_fields = ("id", "code", "created_at", "class_count", "department")


class SubjectClassSerializer(serializers.ModelSerializer):
    teacher = TeacherMiniSerializer(read_only=True)
    student_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Classroom
        fields = ("id", "name", "teacher", "student_count", "is_archived")


class EnrollmentSerializer(serializers.ModelSerializer):
    student = TeacherMiniSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ("id", "student", "joined_at")


class JoinClassSerializer(serializers.Serializer):
    join_code = serializers.CharField(max_length=8)


class EnrollStudentSerializer(serializers.Serializer):
    email = serializers.EmailField()
