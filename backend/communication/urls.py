from django.urls import path

from .views import (
    AnnouncementListCreateView,
    ForumTopicDetailView,
    ForumTopicListCreateView,
    MessageListCreateView,
)

urlpatterns = [
    path("announcements/", AnnouncementListCreateView.as_view(), name="announcements"),
    path("forum/topics/", ForumTopicListCreateView.as_view(), name="forum-topics"),
    path("forum/topics/<int:pk>/", ForumTopicDetailView.as_view(), name="forum-topic-detail"),
    path("messages/", MessageListCreateView.as_view(), name="messages"),
]
