from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AccessibilityAssessment
from .serializers import AccessibilityAssessmentSerializer

class AccessibilityAssessmentViewSet(viewsets.ModelViewSet):
    queryset = AccessibilityAssessment.objects.all()
    serializer_class = AccessibilityAssessmentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        assessment = serializer.save(assessed_by=self.request.user)
        assessment.calculate_score()
        assessment.save()
        assessment.feature.accessibility_score = assessment.overall_score
        assessment.feature.save()

    @action(detail=False, methods=['get'])
    def by_feature(self, request):
        """Get assessment for a specific feature."""
        feature_id = request.query_params.get('feature_id')
        if not feature_id:
            return Response({'error': 'feature_id required'}, status=status.HTTP_400_BAD_REQUEST)
        
        assessments = self.get_queryset().filter(feature_id=feature_id)
        serializer = self.get_serializer(assessments, many=True)
        return Response(serializer.data)
