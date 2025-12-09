from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()

FEATURE_TYPE_CHOICES = (
    ('footbridge', 'Footbridge'),
    ('zebra_crossing', 'Zebra Crossing'),
    ('pedestrian_ramp', 'Pedestrian Ramp'),
    ('sidewalk', 'Sidewalk/Walkway'),
    ('stairs', 'Stairs'),
    ('obstruction', 'Obstruction'),
    ('crossing_without_infrastructure', 'Crossing Without Infrastructure'),
    ('flood_prone_section', 'Flood-Prone Section'),
    ('tactile_paving', 'Tactile Paving'),
    ('traffic_signal', 'Traffic Signal'),
)

STATUS_CHOICES = (
    ('good', 'Good'),
    ('poor', 'Poor'),
    ('dangerous', 'Dangerous'),
    ('unknown', 'Unknown'),
)

class InfrastructureFeature(models.Model):
    """Core model for accessibility infrastructure features."""
    name = models.CharField(max_length=255)
    feature_type = models.CharField(max_length=50, choices=FEATURE_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='unknown')
    location = gis_models.PointField(srid=4326)
    geometry = gis_models.GeometryField(null=True, blank=True)
    street_address = models.CharField(max_length=255, blank=True)
    area_landmark = models.CharField(max_length=255, blank=True)
    county = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    safety_notes = models.TextField(blank=True)
    
    # Accessibility scoring
    accessibility_score = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(100.0)]
    )
    
    # Rating system
    user_rating = models.FloatField(
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(5.0)]
    )
    rating_count = models.PositiveIntegerField(default=0)
    
    # Metadata
    verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    verified_date = models.DateTimeField(null=True, blank=True)
    
    created_by = models.ForeignKey(User, related_name='features_created', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_verified = models.DateTimeField(null=True, blank=True)

    objects = gis_models.GeoManager()

    class Meta:
        db_table = 'features_infrastructurefeature'
        indexes = [
            models.Index(fields=['feature_type', 'status']),
            models.Index(fields=['county']),
            models.Index(fields=['verified']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.get_feature_type_display()})"

    def get_status_color(self):
        colors = {'good': '#00AA00', 'poor': '#FFAA00', 'dangerous': '#C1121F', 'unknown': '#DDDDDD'}
        return colors.get(self.status, '#DDDDDD')


class FeaturePhoto(models.Model):
    """Photos associated with infrastructure features."""
    feature = models.ForeignKey(InfrastructureFeature, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='features/%Y/%m/%d/')
    thumbnail = models.ImageField(upload_to='features/thumbs/%Y/%m/%d/', blank=True)
    medium = models.ImageField(upload_to='features/medium/%Y/%m/%d/', blank=True)
    description = models.TextField(blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    voice_description = models.FileField(upload_to='features/voice/%Y/%m/%d/', blank=True)
    uploader = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    gps_coordinates = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    helpful_votes = models.PositiveIntegerField(default=0)
    quality_rating = models.FloatField(default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(5.0)])

    class Meta:
        db_table = 'features_featurephoto'
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"Photo of {self.feature.name}"


class FeatureRating(models.Model):
    """User ratings for features."""
    feature = models.ForeignKey(InfrastructureFeature, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'features_featurerating'
        unique_together = ['feature', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.feature.name}: {self.rating}★"


class FeatureUpdateLog(models.Model):
    """Log of changes to features for transparency."""
    feature = models.ForeignKey(InfrastructureFeature, on_delete=models.CASCADE, related_name='update_logs')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    field_name = models.CharField(max_length=100)
    old_value = models.TextField(blank=True)
    new_value = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'features_featureupdatelog'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.feature.name} - {self.field_name} updated"
