from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import InfrastructureFeature, FeaturePhoto, FeatureRating

class FeaturePhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeaturePhoto
        fields = ['id', 'image', 'thumbnail', 'medium', 'description', 'alt_text', 
                  'voice_description', 'gps_coordinates', 'uploaded_at', 'helpful_votes', 'quality_rating']

class FeatureRatingSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = FeatureRating
        fields = ['id', 'user_email', 'rating', 'comment', 'created_at']

class InfrastructureFeatureSerializer(GeoFeatureModelSerializer):
    photos = FeaturePhotoSerializer(many=True, read_only=True)
    ratings = FeatureRatingSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    status_color = serializers.CharField(source='get_status_color', read_only=True)

    class Meta:
        model = InfrastructureFeature
        geo_field = 'location'
        fields = ['id', 'name', 'feature_type', 'status', 'street_address', 'area_landmark',
                  'county', 'description', 'safety_notes', 'accessibility_score', 'user_rating',
                  'rating_count', 'verified', 'verified_date', 'created_by_name', 'created_at',
                  'updated_at', 'last_verified', 'photos', 'ratings', 'status_color', 'geometry']

class FeatureListSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = InfrastructureFeature
        geo_field = 'location'
        fields = ['id', 'name', 'feature_type', 'status', 'accessibility_score', 'user_rating', 'geometry']
