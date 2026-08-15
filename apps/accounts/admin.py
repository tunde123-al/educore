from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, UserActivityLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'school', 'is_active']
    list_filter = ['role', 'is_active', 'is_staff', 'school']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('School Information', {
            'fields': ('role', 'school', 'phone', 'is_verified')
        }),
        ('Security', {
            'fields': ('login_attempts', 'locked_until')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'preferred_language', 'timezone', 'created_at']
    search_fields = ['user__username']


@admin.register(UserActivityLog)
class UserActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model', 'created_at']
    list_filter = ['action', 'model', 'created_at']
    search_fields = ['user__username', 'details']
    readonly_fields = ['created_at']