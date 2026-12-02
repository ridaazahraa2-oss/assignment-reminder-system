from django.urls import path

from .views import (
    DeleteAttachmentView,
    GradeSubmissionView,
    StudentAssignmentDetailView,
    StudentAssignmentListView,
    SubmitAssignmentView,
    TeacherAssignmentDetailView,
    TeacherAssignmentListCreateView,
    TeacherStudentAssignmentManageView,
)

urlpatterns = [
    path("teacher/", TeacherAssignmentListCreateView.as_view(), name="teacher-assignments"),
    path("teacher/<int:pk>/", TeacherAssignmentDetailView.as_view(), name="teacher-assignment-detail"),
    path("student/", StudentAssignmentListView.as_view(), name="student-assignments"),
    path("student/<int:pk>/", StudentAssignmentDetailView.as_view(), name="student-assignment-detail"),
    path("student/<int:pk>/submit/", SubmitAssignmentView.as_view(), name="student-submit"),
    path("student/<int:pk>/grade/", GradeSubmissionView.as_view(), name="teacher-grade"),
    path(
        "student/<int:pk>/manage/",
        TeacherStudentAssignmentManageView.as_view(),
        name="teacher-student-assignment-manage",
    ),
    path("attachments/<int:pk>/", DeleteAttachmentView.as_view(), name="delete-attachment"),
]
