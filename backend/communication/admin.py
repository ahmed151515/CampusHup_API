from django.contrib import admin
from .models import ChatGroup, ChatMember, ChatMessage


@admin.register(ChatGroup)
class ChatGroupAdmin(admin.ModelAdmin):
    list_display = ("course", "created_at")
    search_fields = ("course__course_code", "course__course_name")


@admin.register(ChatMember)
class ChatMemberAdmin(admin.ModelAdmin):
    list_display = ("group", "user", "joined_at")
    list_filter = ("group",)
    search_fields = ("user__college_id",)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ("group", "sender", "content", "created_at")
    list_filter = ("group",)
    search_fields = ("sender__college_id", "content")
    ordering = ("-created_at",)
