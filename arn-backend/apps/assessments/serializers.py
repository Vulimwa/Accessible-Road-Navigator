from rest_framework import serializers
from .models import AccessibilityAssessment

class AccessibilityAssessmentSerializer(serializers.ModelSerializer):
    feature_name = serializers.CharField(source='feature.name', read_only=True)
    assessed_by_email = serializers.CharField(source='assessed_by.email', read_only=True)

    class Meta:
        model = AccessibilityAssessment
        fields = ['id', 'feature_name', 'assessed_by_email', 'tactile_paving', 'ramp_condition',
                  'step_quality', 'obstructions', 'visibility', 'traffic_speed', 'lighting',
                  'pedestrian_signals', 'physical_damage', 'drainage', 'overall_score', 'notes',
                  'ai_assisted', 'model_name', 'confidence_score', 'created_at']
