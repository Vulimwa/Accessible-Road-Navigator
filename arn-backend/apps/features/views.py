from rest_framework import viewsets, status, filters, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_gis.filters import DistanceToPointFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance
from .models import InfrastructureFeature, FeaturePhoto, FeatureRating
from .serializers import InfrastructureFeatureSerializer, FeatureListSerializer, FeaturePhotoSerializer, FeatureRatingSerializer

class InfrastructureFeatureViewSet(viewsets.ModelViewSet):
    queryset = InfrastructureFeature.objects.all()
    serializer_class = InfrastructureFeatureSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter, DistanceToPointFilter]
    filterset_fields = ['feature_type', 'status', 'county', 'verified']
    search_fields = ['name', 'street_address', 'area_landmark', 'description']
    ordering_fields = ['created_at', 'accessibility_score', 'user_rating']
    distance_filter_field = 'location'
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FeatureListSerializer
        return InfrastructureFeatureSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """Get features within specified distance."""
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        distance = request.query_params.get('distance', 1000)  # meters
        feature_type = request.query_params.get('type')

        if not lat or not lon:
            return Response({'error': 'lat and lon required'}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.gis.geos import Point
        user_location = Point(float(lon), float(lat), srid=4326)
        
        features = InfrastructureFeature.objects.filter(
            location__distance_lte=(user_location, D(m=int(distance)))
        ).annotate(
            distance=Distance('location', user_location)
        ).order_by('distance')

        if feature_type:
            features = features.filter(feature_type=feature_type)

        serializer = self.get_serializer(features, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def rate(self, request, pk=None):
        """Rate a feature."""
        feature = self.get_object()
        rating = request.data.get('rating')
        comment = request.data.get('comment', '')

        if not rating or not (1 <= int(rating) <= 5):
            return Response({'error': 'Rating must be 1-5'}, status=status.HTTP_400_BAD_REQUEST)

        feature_rating, created = FeatureRating.objects.update_or_create(
            feature=feature,
            user=request.user,
            defaults={'rating': int(rating), 'comment': comment}
        )

        # Update feature's average rating
        avg_rating = feature.ratings.aggregate(models.Avg('rating'))['rating__avg'] or 0
        feature.user_rating = avg_rating
        feature.rating_count = feature.ratings.count()
        feature.save()

        return Response(FeatureRatingSerializer(feature_rating).data)

    @action(detail=True, methods=['get'])
    def geojson(self, request, pk=None):
        """Get single feature as GeoJSON."""
        feature = self.get_object()
        serializer = self.get_serializer(feature)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def geojson_all(self, request):
        """Get all features as GeoJSON FeatureCollection."""
        features = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(features, many=True)
        
        return Response({
            'type': 'FeatureCollection',
            'features': serializer.data
        })
