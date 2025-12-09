from django.contrib import admin
from .models import AccessibilityAssessment

@admin.register(AccessibilityAssessment)
class AccessibilityAssessmentAdmin(admin.ModelAdmin):
    list_display = ('feature', 'overall_score', 'assessed_by', 'ai_assisted', 'created_at')
    list_filter = ('ai_assisted', 'created_at')
    search_fields = ('feature__name', 'notes')
    readonly_fields = ('created_at', 'updated_at', 'overall_score')
