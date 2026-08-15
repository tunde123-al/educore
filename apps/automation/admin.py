from django.contrib import admin
from .models import AutomationRule, AutomatedMessage, AutomationJob, NotificationPreference


@admin.register(AutomationRule)
class AutomationRuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'rule_type', 'is_active', 'frequency', 'priority']
    list_filter = ['rule_type', 'is_active', 'frequency']
    search_fields = ['name']


@admin.register(AutomatedMessage)
class AutomatedMessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'channel', 'status', 'created_at', 'sent_at']
    list_filter = ['channel', 'status']
    search_fields = ['subject', 'content']


@admin.register(AutomationJob)
class AutomationJobAdmin(admin.ModelAdmin):
    list_display = ['job_type', 'status', 'started_at', 'completed_at', 'created_at']
    list_filter = ['job_type', 'status']
    readonly_fields = ['started_at', 'completed_at', 'created_at']


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'email_enabled', 'sms_enabled', 'whatsapp_enabled']
    list_filter = ['email_enabled', 'sms_enabled', 'whatsapp_enabled']
    search_fields = ['user__username']