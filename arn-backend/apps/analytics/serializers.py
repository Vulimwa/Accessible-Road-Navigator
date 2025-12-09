from rest_framework import serializers
from .models import AnalyticsCache, DailyMetrics, HeatmapData

class AnalyticsCacheSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalyticsCache
        fields = ['id', 'metric_name', 'metric_type', 'county', 'value', 'last_updated']

class DailyMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyMetrics
        fields = ['date', 'total_reports', 'approved_reports', 'new_features',
                  'unique_reporters', 'navigation_sessions', 'avg_feature_score']

class HeatmapDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = HeatmapData
        fields = ['location', 'feature_type', 'density_score', 'report_count',
                  'avg_accessibility_score', 'month']
