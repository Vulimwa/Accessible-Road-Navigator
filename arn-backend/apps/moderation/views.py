from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.reports.models import Report, ReportHistory
from apps.reports.serializers import ReportSerializer
from apps.users.models import AuditLog

class IsModerator(permissions.BasePermission):
    """Allow only moderators."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.role in ['moderator', 'admin'] or request.user.is_staff)

class ModerationViewSet(viewsets.ViewSet):
    permission_classes = [IsModerator]

    @action(detail=False, methods=['get'])
    def queue(self, request):
        """Get pending reports for moderation."""
        pending = Report.objects.filter(status='pending').order_by('-created_at')
        serializer = ReportSerializer(pending, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get moderation statistics."""
        total_pending = Report.objects.filter(status='pending').count()
        total_approved = Report.objects.filter(status='approved').count()
        total_rejected = Report.objects.filter(status='rejected').count()

        return Response({
            'pending': total_pending,
            'approved': total_approved,
            'rejected': total_rejected,
            'approval_rate': (total_approved / (total_approved + total_rejected) * 100) if (total_approved + total_rejected) > 0 else 0
        })

    @action(detail=False, methods=['post'])
    def approve_report(self, request):
        """Approve a report."""
        report_id = request.data.get('report_id')
        notes = request.data.get('notes', '')

        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)

        report.status = 'approved'
        report.approved_by = request.user
        report.save()

        ReportHistory.objects.create(
            report=report,
            action='approved',
            changed_by=request.user,
            old_status='pending',
            new_status='approved',
            notes=notes
        )

        AuditLog.objects.create(
            user=request.user,
            action='report_approved',
            target_id=report.id,
            target_type='Report',
            details={'notes': notes}
        )

        return Response({
            'message': 'Report approved',
            'report_id': report_id
        })

    @action(detail=False, methods=['post'])
    def reject_report(self, request):
        """Reject a report."""
        report_id = request.data.get('report_id')
        notes = request.data.get('notes', '')

        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)

        report.status = 'rejected'
        report.save()

        ReportHistory.objects.create(
            report=report,
            action='rejected',
            changed_by=request.user,
            old_status='pending',
            new_status='rejected',
            notes=notes
        )

        return Response({
            'message': 'Report rejected',
            'report_id': report_id
        })

    @action(detail=False, methods=['post'])
    def merge_reports(self, request):
        """Merge two reports."""
        primary_id = request.data.get('primary_id')
        secondary_id = request.data.get('secondary_id')

        try:
            primary = Report.objects.get(id=primary_id)
            secondary = Report.objects.get(id=secondary_id)
        except Report.DoesNotExist:
            return Response({'error': 'One or both reports not found'}, status=status.HTTP_404_NOT_FOUND)

        secondary.merged_with = primary
        secondary.status = 'merged'
        secondary.save()

        ReportHistory.objects.create(
            report=secondary,
            action='merged',
            changed_by=request.user,
            old_status='pending',
            new_status='merged',
            notes=f'Merged into report {primary_id}'
        )

        return Response({
            'message': 'Reports merged',
            'primary_id': primary_id,
            'secondary_id': secondary_id
        })

    @action(detail=False, methods=['get'])
    def audit_trail(self, request):
        """Get audit trail for reports."""
        report_id = request.query_params.get('report_id')
        
        if report_id:
            history = ReportHistory.objects.filter(report_id=report_id)
        else:
            history = ReportHistory.objects.all()

        data = []
        for record in history:
            data.append({
                'action': record.action,
                'changed_by': record.changed_by.username if record.changed_by else 'System',
                'old_status': record.old_status,
                'new_status': record.new_status,
                'notes': record.notes,
                'timestamp': record.timestamp
            })

        return Response(data)
