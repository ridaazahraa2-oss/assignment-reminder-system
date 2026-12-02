from django.urls import path

from .views import AnalyticsPdfView, AnalyticsView

urlpatterns = [
    path("", AnalyticsView.as_view(), name="analytics"),
    path("pdf/", AnalyticsPdfView.as_view(), name="analytics-pdf"),
]
