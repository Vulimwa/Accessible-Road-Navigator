from rest_framework import viewsets, status, filters, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance
from datetime import timedelta
from .models import Report, ReportMedia, ReportVote, ReportHistory
from .serializers import ReportSerializer, ReportCreateSerializer, ReportListSerializer, ReportMediaSerializer
from apps.users.models import AuditLog

class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'severity', 'status', 'anonymous']
    search_fields = ['description', 'street_address', 'area_landmark']
    ordering_fields = ['created_at', 'helpful_count', 'severity']
    throttle_scope = 'reports'

    def get_serializer_class(self):
        if self.action == 'create' or self.action == 'partial_update':
            return ReportCreateSerializer
        if self.action == 'list':
            return ReportListSerializer
        return ReportSerializer

    def perform_create(self, serializer):
        report = serializer.save(reported_by=self.request.user)
        
        # Process media if included
        files = self.request.FILES.getlist('media')
        for file in files:
            ReportMedia.objects.create(
                report=report,
                file=file,
                media_type='photo' if file.content_type.startswith('image') else 'audio',
                file_size=file.size,
                mime_type=file.content_type,
                uploaded_by=self.request.user
            )

        # Create initial history record
        ReportHistory.objects.create(
            report=report,
            action='created',
            changed_by=self.request.user,
            new_status='pending'
        )

        # Log audit
        AuditLog.objects.create(
            user=self.request.user,
            action='report_created',
            target_id=report.id,
            target_type='Report',
            details={'category': report.category, 'severity': report.severity}
        )

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """Get reports within specified distance."""
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        distance = request.query_params.get('distance', 500)  # meters

        if not lat or not lon:
            return Response({'error': 'lat and lon required'}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.gis.geos import Point
        user_location = Point(float(lon), float(lat), srid=4326)
        
        reports = Report.objects.filter(
            location__distance_lte=(user_location, D(m=int(distance))),
            status='approved'
        ).annotate(
            distance=Distance('location', user_location)
        ).order_by('distance')

        serializer = self.get_serializer(reports, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def vote(self, request, pk=None):
        """Vote on report usefulness."""
        report = self.get_object()
        vote = request.data.get('vote')

        if vote not in ['helpful', 'not_helpful']:
            return Response({'error': 'Invalid vote'}, status=status.HTTP_400_BAD_REQUEST)

        report_vote, created = ReportVote.objects.update_or_create(
            report=report,
            user=request.user,
            defaults={'vote': vote}
        )

        # Update counts
        report.helpful_count = report.votes.filter(vote='helpful').count()
        report.not_helpful_count = report.votes.filter(vote='not_helpful').count()
        report.save()

        return Response({'message': f'Voted {vote}'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def approve(self, request, pk=None):
        """Approve a report."""
        report = self.get_object()
        report.status = 'approved'
        report.approved_by = request.user
        report.save()

        ReportHistory.objects.create(
            report=report,
            action='approved',
            changed_by=request.user,
            old_status='pending',
            new_status='approved',
            notes=request.data.get('notes', '')
        )

        AuditLog.objects.create(
            user=request.user,
            action='report_approved',
            target_id=report.id,
            target_type='Report'
        )

        return Response({'message': 'Report approved'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def reject(self, request, pk=None):
        """Reject a report."""
        report = self.get_object()
        report.status = 'rejected'
        report.save()

        ReportHistory.objects.create(
            report=report,
            action='rejected',
            changed_by=request.user,
            old_status='pending',
            new_status='rejected',
            notes=request.data.get('notes', '')
        )

        return Response({'message': 'Report rejected'})

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def pending(self, request):
        """Get pending reports for moderation."""
        pending_reports = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(pending_reports, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAdminUser])
    def cleanup_expired(self, request):
        """Mark old reports as expired."""
        expiry_days = int(request.query_params.get('days', 90))
        cutoff_date = timezone.now() - timedelta(days=expiry_days)
        
        expired = Report.objects.filter(created_at__lt=cutoff_date, status='pending')
        count = expired.count()
        expired.update(status='expired')

        return Response({'message': f'{count} reports marked as expired'})
