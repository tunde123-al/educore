from django.contrib import admin
from .models import (
    Conversation, 
    Message, 
    ChatbotPermission, 
    ChatbotSession, 
    ChatbotFeedback,
    ParentConversation,
    ParentMessage,
    ParentQueryHistory,
    ParentAccessToken
)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'created_at', 'updated_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'content_preview', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['content']
    readonly_fields = ['created_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(ChatbotPermission)
class ChatbotPermissionAdmin(admin.ModelAdmin):
    list_display = ['user', 'can_access', 'can_view_financial', 'can_view_attendance', 'can_generate_reports']
    list_filter = ['can_access', 'can_view_financial', 'can_view_attendance']
    search_fields = ['user__username']


@admin.register(ChatbotSession)
class ChatbotSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'session_id', 'conversation', 'expires_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__username', 'session_id']


@admin.register(ChatbotFeedback)
class ChatbotFeedbackAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'rating', 'is_helpful', 'created_at']
    list_filter = ['rating', 'is_helpful', 'created_at']
    search_fields = ['user__username', 'comment']


@admin.register(ParentConversation)
class ParentConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'guardian', 'student', 'created_at', 'updated_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'guardian__first_name', 'guardian__last_name', 'student__first_name', 'student__last_name']


@admin.register(ParentMessage)
class ParentMessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'content_preview', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['content']
    readonly_fields = ['created_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'


@admin.register(ParentQueryHistory)
class ParentQueryHistoryAdmin(admin.ModelAdmin):
    list_display = ['guardian', 'student', 'query_type', 'created_at', 'was_helpful']
    list_filter = ['query_type', 'was_helpful', 'created_at']
    search_fields = ['guardian__first_name', 'guardian__last_name', 'student__first_name', 'student__last_name']


@admin.register(ParentAccessToken)
class ParentAccessTokenAdmin(admin.ModelAdmin):
    list_display = ['guardian', 'student', 'token', 'expires_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['guardian__first_name', 'guardian__last_name', 'student__first_name', 'student__last_name', 'token']