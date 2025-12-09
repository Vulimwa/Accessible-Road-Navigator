from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import Report, ReportMedia, ReportVote, ReportHistory
from apps.users.serializers import CustomUserSerializer

class ReportMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportMedia
        fields = ['id', 'media_type', 'file', 'thumbnail', 'description', 'alt_text',
                  'voice_description', 'duration', 'uploaded_at', 'virus_scanned', 'scan_result']

class ReportVoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportVote
        fields = ['id', 'vote', 'created_at']

class ReportHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.CharField(source='changed_by.username', read_only=True)

    class Meta:
        model = ReportHistory
        fields = ['id', 'action', 'changed_by_name', 'old_status', 'new_status', 'notes', 'timestamp']

class ReportSerializer(GeoFeatureModelSerializer):
    media = ReportMediaSerializer(many=True, read_only=True)
    history = ReportHistorySerializer(many=True, read_only=True)
    reported_by_email = serializers.CharField(source='reported_by.email', read_only=True)
    helpful_ratio = serializers.SerializerMethodField()

    class Meta:
        model = Report
        geo_field = 'location'
        fields = ['id', 'category', 'severity', 'street_address', 'area_landmark',
                  'description', 'status', 'reported_by_email', 'anonymous', 'gps_accuracy',
                  'gps_timestamp', 'approval_notes', 'helpful_count', 'not_helpful_count',
                  'helpful_ratio', 'created_at', 'updated_at', 'expires_at', 'media',
                  'history', 'geometry']

    def get_helpful_ratio(self, obj):
        return obj.helpful_ratio()

class ReportCreateSerializer(GeoFeatureModelSerializer):
    media = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        write_only=True
    )

    class Meta:
        model = Report
        geo_field = 'location'
        fields = ['id', 'category', 'severity', 'street_address', 'area_landmark',
                  'description', 'anonymous', 'gps_accuracy', 'gps_timestamp', 'media', 'geometry']

class ReportListSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = Report
        geo_field = 'location'
        fields = ['id', 'category', 'severity', 'status', 'helpful_count', 'created_at', 'geometry']
