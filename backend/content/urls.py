from django.urls import path

from .views import MaterialDeleteView, MaterialDownloadView, MaterialListCreateView

urlpatterns = [
    path("", MaterialListCreateView.as_view(), name="materials"),
    path("<int:pk>/", MaterialDeleteView.as_view(), name="material-delete"),
    path("<int:pk>/download/", MaterialDownloadView.as_view(), name="material-download"),
]
