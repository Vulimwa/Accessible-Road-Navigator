from django.db import models
from django.contrib.gis.db import models as gis_models

class AnalyticsCache(models.Model):
    """Cached analytics data for performance."""
    metric_name = models.CharField(max_length=100, unique=True)
    metric_type = models.CharField(max_length=50)  # 'count', 'average', 'heatmap', etc.
    county = models.CharField(max_length=100, blank=True)
    value = models.JSONField()
    last_updated = models.DateTimeField(auto_now=True)
    cache_ttl_hours = models.PositiveIntegerField(default=24)

    class Meta:
        db_table = 'analytics_analyticscache'

    def __str__(self):
        return f"{self.metric_name} ({self.county or 'National'})"


class DailyMetrics(models.Model):
    """Daily aggregated metrics."""
    date = models.DateField(unique=True)
    total_reports = models.PositiveIntegerField(default=0)
    approved_reports = models.PositiveIntegerField(default=0)
    new_features = models.PositiveIntegerField(default=0)
    unique_reporters = models.PositiveIntegerField(default=0)
    navigation_sessions = models.PositiveIntegerField(default=0)
    avg_feature_score = models.FloatField(default=0)

    class Meta:
        db_table = 'analytics_dailymetrics'
        ordering = ['-date']

    def __str__(self):
        return f"Metrics for {self.date}"


class HeatmapData(models.Model):
    """Pre-calculated heatmap points for performance."""
    location = gis_models.PointField(srid=4326)
    feature_type = models.CharField(max_length=50)
    density_score = models.FloatField()
    report_count = models.PositiveIntegerField()
    avg_accessibility_score = models.FloatField()
    month = models.CharField(max_length=7)  # YYYY-MM format

    objects = gis_models.GeoManager()

    class Meta:
        db_table = 'analytics_heatmapdata'

    def __str__(self):
        return f"Heatmap {self.feature_type} - {self.month}"
