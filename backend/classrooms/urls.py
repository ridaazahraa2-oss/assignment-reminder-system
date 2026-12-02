from django.urls import path

from .views import (
    ClassroomDetailView,
    ClassroomListCreateView,
    DepartmentDetailView,
    DepartmentListCreateView,
    EnrollStudentView,
    JoinClassView,
    LeaveClassView,
    SectionListCreateView,
    SubjectDetailView,
    SubjectListCreateView,
)

urlpatterns = [
    path("", ClassroomListCreateView.as_view(), name="classroom-list"),
    path("join/", JoinClassView.as_view(), name="classroom-join"),
    path("<int:pk>/", ClassroomDetailView.as_view(), name="classroom-detail"),
    path("<int:pk>/leave/", LeaveClassView.as_view(), name="classroom-leave"),
    path("<int:pk>/enroll/", EnrollStudentView.as_view(), name="classroom-enroll"),
    path("<int:pk>/sections/", SectionListCreateView.as_view(), name="classroom-sections"),
]

department_urlpatterns = [
    path("", DepartmentListCreateView.as_view(), name="department-list"),
    path("<int:pk>/", DepartmentDetailView.as_view(), name="department-detail"),
]

subject_urlpatterns = [
    path("", SubjectListCreateView.as_view(), name="subject-list"),
    path("<int:pk>/", SubjectDetailView.as_view(), name="subject-detail"),
]
