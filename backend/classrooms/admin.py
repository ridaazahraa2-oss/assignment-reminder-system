from django.contrib import admin

from .models import Classroom, CourseSection, Department, Enrollment, Subject


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_active",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "department", "is_active")
    search_fields = ("code", "name")
    list_filter = ("department", "is_active")


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ("name", "subject", "department", "join_code", "teacher", "is_archived")
    search_fields = ("name", "join_code", "subject__name")
    list_filter = ("department", "subject", "is_archived")


@admin.register(CourseSection)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "order")


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "classroom", "joined_at")
