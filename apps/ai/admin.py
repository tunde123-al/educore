from django.contrib import admin
from .models import AIConfig, AIConversation, AIDocument, AIUsage


@admin.register(AIConfig)
class AIConfigAdmin(admin.ModelAdmin):
    list_display = ['name', 'provider', 'model', 'is_active', 'created_at']
    list_filter = ['provider', 'is_active']
    search_fields = ['name', 'provider', 'model']


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'provider', 'model', 'updated_at']
    list_filter = ['provider', 'model']
    search_fields = ['title', 'user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AIDocument)
class AIDocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'document_id', 'indexed_at']
    search_fields = ['title', 'document_id']
    readonly_fields = ['indexed_at']


@admin.register(AIUsage)
class AIUsageAdmin(admin.ModelAdmin):
    list_display = ['user', 'provider', 'model', 'request_type', 'cost', 'created_at']
    list_filter = ['provider', 'model', 'request_type']
    search_fields = ['user__username']
    readonly_fields = ['created_at']