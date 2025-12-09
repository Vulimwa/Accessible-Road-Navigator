from django.contrib import admin
from django.contrib.gis.admin import GeoModelAdmin
from .models import Report, ReportMedia, ReportVote, ReportHistory

@admin.register(Report)
class ReportAdmin(GeoModelAdmin):
    list_display = ('category', 'severity', 'status', 'reported_by', 'created_at')
    list_filter = ('category', 'severity', 'status', 'created_at')
    search_fields = ('description', 'street_address', 'area_landmark')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(ReportMedia)
class ReportMediaAdmin(admin.ModelAdmin):
    list_display = ('report', 'media_type', 'uploaded_by', 'uploaded_at', 'virus_scanned')
    list_filter = ('media_type', 'virus_scanned', 'uploaded_at')
    readonly_fields = ('uploaded_at',)

@admin.register(ReportVote)
class ReportVoteAdmin(admin.ModelAdmin):
    list_display = ('report', 'user', 'vote', 'created_at')
    list_filter = ('vote', 'created_at')

@admin.register(ReportHistory)
class ReportHistoryAdmin(admin.ModelAdmin):
    list_display = ('report', 'action', 'changed_by', 'timestamp')
    list_filter = ('action', 'timestamp')
    readonly_fields = ('timestamp',)
