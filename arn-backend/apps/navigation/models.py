from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.auth import get_user_model
from apps.features.models import InfrastructureFeature

User = get_user_model()

class NavigationSession(models.Model):
    """Track navigation sessions for analytics."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    source = gis_models.PointField(srid=4326)
    destination_feature = models.ForeignKey(InfrastructureFeature, on_delete=models.SET_NULL, null=True)
    instruction_count = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    duration_minutes = models.FloatField(null=True, blank=True)
    
    objects = gis_models.GeoManager()

    class Meta:
        db_table = 'navigation_navigationsession'
        ordering = ['-started_at']

    def __str__(self):
        return f"Navigation to {self.destination_feature}"


class NavigationInstruction(models.Model):
    """Turn-by-turn instructions."""
    session = models.ForeignKey(NavigationSession, on_delete=models.CASCADE, related_name='instructions')
    sequence = models.PositiveIntegerField()
    instruction_text = models.TextField()
    instruction_audio = models.FileField(upload_to='navigation/audio/%Y/%m/%d/', blank=True)
    distance_meters = models.FloatField(null=True, blank=True)
    direction = models.CharField(max_length=50, blank=True)  # 'straight', 'left', 'right', etc.
    waypoint = gis_models.PointField(srid=4326, null=True, blank=True)
    spoken_instruction = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = gis_models.GeoManager()

    class Meta:
        db_table = 'navigation_navigationinstruction'
        ordering = ['sequence']

    def __str__(self):
        return f"Step {self.sequence}: {self.instruction_text[:50]}"
