from django.contrib import admin

from .models import Quiz, Question, QuizAttempt


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "published")
    inlines = [QuestionInline]


@admin.register(QuizAttempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("student", "quiz", "score", "submitted_at")
