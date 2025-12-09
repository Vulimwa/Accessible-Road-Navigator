from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import NavigationSession, NavigationInstruction

class NavigationInstructionSerializer(serializers.ModelSerializer):
    class Meta:
        model = NavigationInstruction
        fields = ['id', 'sequence', 'instruction_text', 'instruction_audio', 'distance_meters',
                  'direction', 'spoken_instruction']

class NavigationSessionSerializer(GeoFeatureModelSerializer):
    instructions = NavigationInstructionSerializer(many=True, read_only=True)

    class Meta:
        model = NavigationSession
        geo_field = 'source'
        fields = ['id', 'user', 'destination_feature', 'instruction_count', 'started_at',
                  'ended_at', 'completed', 'duration_minutes', 'instructions', 'geometry']
