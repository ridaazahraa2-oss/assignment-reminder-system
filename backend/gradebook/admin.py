from django.contrib import admin

from .models import GradeComment


@admin.register(GradeComment)
class GradeCommentAdmin(admin.ModelAdmin):
    list_display = ("classroom", "student")
