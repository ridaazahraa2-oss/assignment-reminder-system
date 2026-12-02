from django.contrib import admin

from .models import Announcement, DirectMessage, ForumTopic


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "classroom", "author", "created_at")


@admin.register(ForumTopic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("title", "forum", "author")


@admin.register(DirectMessage)
class DMAdmin(admin.ModelAdmin):
    list_display = ("sender", "recipient", "created_at", "is_read")
