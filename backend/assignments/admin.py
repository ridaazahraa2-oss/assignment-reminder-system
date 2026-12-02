from django.contrib import admin

from .models import (
    Assignment,
    AssignmentAttachment,
    AssignmentChangeLog,
    StudentAssignment,
    Submission,
)


class AttachmentInline(admin.TabularInline):
    model = AssignmentAttachment
    extra = 0


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "deadline", "created_by")
    inlines = [AttachmentInline]


@admin.register(StudentAssignment)
class StudentAssignmentAdmin(admin.ModelAdmin):
    list_display = ("student", "assignment", "priority", "status")
    list_filter = ("priority", "status")


@admin.register(AssignmentChangeLog)
class ChangeLogAdmin(admin.ModelAdmin):
    list_display = ("assignment_title", "change_type", "changed_by", "created_at")


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("student_assignment", "is_late", "grade", "submitted_at")
