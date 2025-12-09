from django.contrib import admin
from .models import AnalyticsCache, DailyMetrics, HeatmapData

@admin.register(AnalyticsCache)
class AnalyticsCacheAdmin(admin.ModelAdmin):
    list_display = ('metric_name', 'metric_type', 'county', 'last_updated')
    list_filter = ('metric_type', 'county')
    readonly_fields = ('last_updated',)

@admin.register(DailyMetrics)
class DailyMetricsAdmin(admin.ModelAdmin):
    list_display = ('date', 'total_reports', 'approved_reports', 'navigation_sessions')
    list_filter = ('date',)

@admin.register(HeatmapData)
class HeatmapDataAdmin(admin.ModelAdmin):
    list_display = ('feature_type', 'month', 'density_score', 'report_count')
    list_filter = ('feature_type', 'month')
