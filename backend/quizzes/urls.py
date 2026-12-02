from django.urls import path

from .views import (
    GradeAttemptView,
    QuizDetailView,
    QuizListCreateView,
    QuizResultsView,
    StartQuizView,
    SubmitQuizView,
)

urlpatterns = [
    path("", QuizListCreateView.as_view(), name="quiz-list"),
    path("<int:pk>/", QuizDetailView.as_view(), name="quiz-detail"),
    path("<int:pk>/start/", StartQuizView.as_view(), name="quiz-start"),
    path("<int:pk>/submit/", SubmitQuizView.as_view(), name="quiz-submit"),
    path("<int:pk>/results/", QuizResultsView.as_view(), name="quiz-results"),
    path("attempts/<int:pk>/grade/", GradeAttemptView.as_view(), name="quiz-grade-attempt"),
]
