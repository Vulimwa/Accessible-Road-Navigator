from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from apps.reports.models import ReportMedia
from apps.features.models import FeaturePhoto

class MediaUploadViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = (MultiPartParser, FormParser)

    @action(detail=False, methods=['post'])
    def upload_report_media(self, request):
        """Upload media to a report."""
        from apps.reports.serializers import ReportMediaSerializer
        
        report_id = request.data.get('report_id')
        files = request.FILES.getlist('files')

        if not report_id or not files:
            return Response({'error': 'report_id and files required'}, status=status.HTTP_400_BAD_REQUEST)

        from apps.reports.models import Report
        try:
            report = Report.objects.get(id=report_id)
        except Report.DoesNotExist:
            return Response({'error': 'Report not found'}, status=status.HTTP_404_NOT_FOUND)

        uploaded_media = []
        for file in files:
            media = ReportMedia.objects.create(
                report=report,
                file=file,
                media_type='photo' if file.content_type.startswith('image') else 'audio',
                file_size=file.size,
                mime_type=file.content_type,
                uploaded_by=request.user
            )
            uploaded_media.append(ReportMediaSerializer(media).data)

        return Response({
            'message': f'{len(uploaded_media)} files uploaded',
            'media': uploaded_media
        }, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def upload_feature_photo(self, request):
        """Upload photo to a feature."""
        feature_id = request.data.get('feature_id')
        file = request.FILES.get('file')

        if not feature_id or not file:
            return Response({'error': 'feature_id and file required'}, status=status.HTTP_400_BAD_REQUEST)

        from apps.features.models import InfrastructureFeature
        try:
            feature = InfrastructureFeature.objects.get(id=feature_id)
        except InfrastructureFeature.DoesNotExist:
            return Response({'error': 'Feature not found'}, status=status.HTTP_404_NOT_FOUND)

        from apps.features.serializers import FeaturePhotoSerializer
        photo = FeaturePhoto.objects.create(
            feature=feature,
            image=file,
            uploader=request.user,
            description=request.data.get('description', ''),
            alt_text=request.data.get('alt_text', '')
        )

        return Response(FeaturePhotoSerializer(photo).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def presigned_url(self, request):
        """Generate presigned URL for direct S3 upload."""
        filename = request.query_params.get('filename')
        file_type = request.query_params.get('type')

        if not filename or not file_type:
            return Response({'error': 'filename and type required'}, status=status.HTTP_400_BAD_REQUEST)

        # Implement S3 presigned URL generation here
        # This is a stub - actual implementation depends on AWS SDK
        return Response({
            'presigned_url': f'https://example-s3.amazonaws.com/upload/{filename}',
            'expires_in': 3600
        })
