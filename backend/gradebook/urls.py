from django.urls import path

from .views import GradebookView

urlpatterns = [
    path("", GradebookView.as_view(), name="gradebook"),
]
