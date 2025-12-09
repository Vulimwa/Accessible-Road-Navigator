from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.features.models import InfrastructureFeature

User = get_user_model()

CRITERIA_WEIGHTS = {
    'tactile_paving': 10,
    'ramp_condition': 15,
    'step_quality': 12,
    'obstructions': 15,
    'visibility': 10,
    'traffic_speed': 10,
    'lighting': 10,
    'pedestrian_signals': 12,
    'physical_damage': 10,
    'drainage': 6,
}

class AccessibilityAssessment(models.Model):
    """Accessibility scoring for infrastructure features."""
    feature = models.ForeignKey(InfrastructureFeature, on_delete=models.CASCADE, related_name='assessments')
    assessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    # Scoring criteria (0-10 scale)
    tactile_paving = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    ramp_condition = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    step_quality = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    obstructions = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    visibility = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    traffic_speed = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    lighting = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    pedestrian_signals = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    physical_damage = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    drainage = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(10)])
    
    # Computed score
    overall_score = models.FloatField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Normalized 0-100 accessibility index"
    )
    
    notes = models.TextField(blank=True)
    methodology = models.CharField(max_length=255, blank=True)
    ai_assisted = models.BooleanField(default=False)
    model_name = models.CharField(max_length=255, blank=True)
    model_version = models.CharField(max_length=50, blank=True)
    confidence_score = models.FloatField(
        default=1.0,
        validators=[MinValueValidator(0), MaxValueValidator(1)]
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'assessments_accessibilityassessment'
        ordering = ['-created_at']

    def __str__(self):
        return f"Assessment of {self.feature.name}"

    def calculate_score(self):
        """Calculate weighted accessibility index."""
        scores = [
            self.tactile_paving * CRITERIA_WEIGHTS['tactile_paving'],
            self.ramp_condition * CRITERIA_WEIGHTS['ramp_condition'],
            self.step_quality * CRITERIA_WEIGHTS['step_quality'],
            self.obstructions * CRITERIA_WEIGHTS['obstructions'],
            self.visibility * CRITERIA_WEIGHTS['visibility'],
            self.traffic_speed * CRITERIA_WEIGHTS['traffic_speed'],
            self.lighting * CRITERIA_WEIGHTS['lighting'],
            self.pedestrian_signals * CRITERIA_WEIGHTS['pedestrian_signals'],
            self.physical_damage * CRITERIA_WEIGHTS['physical_damage'],
            self.drainage * CRITERIA_WEIGHTS['drainage'],
        ]
        total_weight = sum(CRITERIA_WEIGHTS.values())
        self.overall_score = (sum(scores) / total_weight) if total_weight > 0 else 0
        return self.overall_score
