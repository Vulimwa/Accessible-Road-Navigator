from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance
from apps.features.models import InfrastructureFeature
from .models import NavigationSession, NavigationInstruction
from .serializers import NavigationSessionSerializer, NavigationInstructionSerializer

class NavigationViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @action(detail=False, methods=['get'])
    def nearest(self, request):
        """Find nearest accessible infrastructure."""
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        feature_type = request.query_params.get('type', 'footbridge')
        distance = request.query_params.get('distance', 5000)

        if not lat or not lon:
            return Response({'error': 'lat and lon required'}, status=status.HTTP_400_BAD_REQUEST)

        user_location = Point(float(lon), float(lat), srid=4326)
        nearest = InfrastructureFeature.objects.filter(
            feature_type=feature_type,
            status__in=['good', 'poor']
        ).annotate(
            distance_to_user=Distance('location', user_location)
        ).filter(
            distance_to_user__lte=D(m=int(distance))
        ).order_by('distance_to_user').first()

        if not nearest:
            return Response({
                'message': f'No {feature_type} found within {distance}m',
                'nearest': None
            })

        return Response({
            'feature': {
                'id': nearest.id,
                'name': nearest.name,
                'type': nearest.feature_type,
                'status': nearest.status,
                'latitude': nearest.location.y,
                'longitude': nearest.location.x,
                'distance_meters': nearest.distance_to_user.m,
                'accessibility_score': nearest.accessibility_score,
                'description': nearest.description,
                'safety_notes': nearest.safety_notes,
            },
            'navigation_hint': f"Proceed to the {nearest.get_feature_type_display()} {nearest.distance_to_user.m:.0f} meters away"
        })

    @action(detail=False, methods=['post'])
    def start_session(self, request):
        """Start a navigation session."""
        lat = request.data.get('lat')
        lon = request.data.get('lon')
        feature_id = request.data.get('feature_id')

        if not (lat and lon and feature_id):
            return Response({'error': 'lat, lon, and feature_id required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            feature = InfrastructureFeature.objects.get(id=feature_id)
        except InfrastructureFeature.DoesNotExist:
            return Response({'error': 'Feature not found'}, status=status.HTTP_404_NOT_FOUND)

        source = Point(float(lon), float(lat), srid=4326)
        session = NavigationSession.objects.create(
            user=request.user if request.user.is_authenticated else None,
            source=source,
            destination_feature=feature
        )

        return Response({
            'session_id': session.id,
            'message': f'Navigation session started to {feature.name}',
            'destination': {
                'name': feature.name,
                'latitude': feature.location.y,
                'longitude': feature.location.x,
            }
        })

    @action(detail=False, methods=['get'])
    def next_instruction(self, request):
        """Get next navigation instruction."""
        session_id = request.query_params.get('session_id')
        if not session_id:
            return Response({'error': 'session_id required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            session = NavigationSession.objects.get(id=session_id)
        except NavigationSession.DoesNotExist:
            return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)

        next_instruction = session.instructions.filter(
            sequence=session.instruction_count + 1
        ).first()

        if not next_instruction:
            return Response({
                'message': 'You have arrived at your destination',
                'instruction': None
            })

        return Response(NavigationInstructionSerializer(next_instruction).data)
