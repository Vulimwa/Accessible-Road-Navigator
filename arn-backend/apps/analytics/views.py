from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from apps.features.models import InfrastructureFeature
from apps.reports.models import Report
from .models import AnalyticsCache, DailyMetrics, HeatmapData
from .serializers import AnalyticsCacheSerializer, DailyMetricsSerializer, HeatmapDataSerializer

class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics."""
        county = request.query_params.get('county')
        
        features = InfrastructureFeature.objects.all()
        reports = Report.objects.all()
        
        if county:
            features = features.filter(county=county)
            reports = reports.filter(location__within=county)  # Simplified

        stats = {
            'total_features': features.count(),
            'good_features': features.filter(status='good').count(),
            'poor_features': features.filter(status='poor').count(),
            'dangerous_features': features.filter(status='dangerous').count(),
            'total_reports': reports.count(),
            'approved_reports': reports.filter(status='approved').count(),
            'pending_reports': reports.filter(status='pending').count(),
            'avg_accessibility_score': features.aggregate(Avg('accessibility_score'))['accessibility_score__avg'] or 0,
            'feature_types': dict(features.values('feature_type').annotate(count=Count('id')).values_list('feature_type', 'count')),
        }

        return Response(stats)

    @action(detail=False, methods=['get'])
    def trend_analysis(self, request):
        """Get trends over time."""
        days = int(request.query_params.get('days', 30))
        cutoff_date = timezone.now() - timedelta(days=days)

        daily_metrics = DailyMetrics.objects.filter(date__gte=cutoff_date).order_by('date')
        serializer = DailyMetricsSerializer(daily_metrics, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def heatmap_data(self, request):
        """Get heatmap data for visualization."""
        month = request.query_params.get('month')
        feature_type = request.query_params.get('type')

        heatmap = HeatmapData.objects.all()
        if month:
            heatmap = heatmap.filter(month=month)
        if feature_type:
            heatmap = heatmap.filter(feature_type=feature_type)

        serializer = HeatmapDataSerializer(heatmap, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def recommendations(self, request):
        """Get recommendations for interventions."""
        county = request.query_params.get('county')

        dangerous = InfrastructureFeature.objects.filter(status='dangerous')
        if county:
            dangerous = dangerous.filter(county=county)

        top_interventions = dangerous.annotate(
            report_count=Count('assessments')
        ).order_by('-accessibility_score')[:10]

        recommendations = []
        for feature in top_interventions:
            recommendations.append({
                'feature_id': feature.id,
                'name': feature.name,
                'type': feature.feature_type,
                'location': {'lat': feature.location.y, 'lon': feature.location.x},
                'accessibility_score': feature.accessibility_score,
                'impact_potential': 'high' if feature.accessibility_score < 30 else 'medium',
                'recommended_action': f"Repair {feature.get_feature_type_display()}"
            })

        return Response(recommendations)
