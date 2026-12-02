from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from classrooms.urls import department_urlpatterns, subject_urlpatterns

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/classes/", include("classrooms.urls")),
    path(
        "api/departments/",
        include((department_urlpatterns, "classrooms"), namespace="departments"),
    ),
    path(
        "api/subjects/",
        include((subject_urlpatterns, "classrooms"), namespace="subjects"),
    ),
    path("api/assignments/", include("assignments.urls")),
    path("api/notifications/", include("notifications.urls")),
    path("api/analytics/", include("analytics.urls")),
    path("api/quizzes/", include("quizzes.urls")),
    path("api/communication/", include("communication.urls")),
    path("api/content/", include("content.urls")),
    path("api/gradebook/", include("gradebook.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
