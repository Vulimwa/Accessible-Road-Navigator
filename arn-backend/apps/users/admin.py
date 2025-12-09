from django.contrib import admin
from .models import CustomUser, UserProfile, AuditLog

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_verified', 'created_at')
    list_filter = ('role', 'is_verified', 'accessibility_mode')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'county', 'reports_count', 'preferred_language')
    list_filter = ('preferred_language', 'notifications_enabled')
    search_fields = ('user__username', 'county')

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('action', 'user', 'target_type', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('user__username', 'target_type')
    readonly_fields = ('timestamp',)
