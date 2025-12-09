from django.db import models
from django.contrib.gis.db import models as gis_models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

REPORT_CATEGORY_CHOICES = (
    ('missing_zebra', 'Missing Zebra Paint'),
    ('broken_bridge', 'Broken Bridge Steps'),
    ('damaged_ramp', 'Damaged Ramp'),
    ('blocked_walkway', 'Blocked Pedestrian Walkway'),
    ('flooded_crossing', 'Flooded Crossing'),
    ('no_tactile_paving', 'No Tactile Paving'),
    ('fast_traffic', 'Fast-Moving Traffic'),
    ('poor_visibility', 'Poor Visibility'),
    ('accident', 'Accident'),
    ('other_hazard', 'Other Hazard'),
)

SEVERITY_CHOICES = (
    ('low', 'Low'),
    ('medium', 'Medium'),
    ('high', 'High'),
    ('critical', 'Critical'),
)

REPORT_STATUS_CHOICES = (
    ('pending', 'Pending Review'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
    ('merged', 'Merged'),
    ('expired', 'Expired'),
)

class Report(models.Model):
    """Crowdsourced hazard/accessibility report."""
    category = models.CharField(max_length=50, choices=REPORT_CATEGORY_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    location = gis_models.PointField(srid=4326)
    street_address = models.CharField(max_length=255, blank=True)
    area_landmark = models.CharField(max_length=255, blank=True)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=REPORT_STATUS_CHOICES, default='pending')
    
    # User information
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='reports')
    anonymous = models.BooleanField(default=False)
    
    # GPS metadata
    gps_accuracy = models.FloatField(null=True, blank=True)  # meters
    gps_timestamp = models.DateTimeField(null=True, blank=True)
    
    # Moderation
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='approved_reports')
    approval_notes = models.TextField(blank=True)
    merged_with = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='merged_reports')
    
    # Community engagement
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    
    # Lifecycle
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    objects = gis_models.GeoManager()

    class Meta:
        db_table = 'reports_report'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['category', 'severity']),
            models.Index(fields=['reported_by']),
        ]

    def __str__(self):
        return f"{self.get_category_display()} - {self.get_severity_display()}"

    def is_expired(self):
        if self.expires_at and timezone.now() > self.expires_at:
            self.status = 'expired'
            self.save()
            return True
        return False

    def helpful_ratio(self):
        total = self.helpful_count + self.not_helpful_count
        return (self.helpful_count / total * 100) if total > 0 else 0


class ReportMedia(models.Model):
    """Photos and audio attached to reports."""
    MEDIA_TYPE_CHOICES = (
        ('photo', 'Photo'),
        ('audio', 'Audio Note'),
        ('video', 'Video'),
    )
    
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='media')
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPE_CHOICES)
    file = models.FileField(upload_to='reports/%Y/%m/%d/')
    thumbnail = models.ImageField(upload_to='reports/thumbs/%Y/%m/%d/', blank=True, null=True)
    description = models.CharField(max_length=500, blank=True)
    alt_text = models.CharField(max_length=255, blank=True)
    voice_description = models.FileField(upload_to='reports/voice/%Y/%m/%d/', blank=True)
    duration = models.FloatField(null=True, blank=True)  # seconds for audio/video
    file_size = models.BigIntegerField()
    mime_type = models.CharField(max_length=50)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    virus_scanned = models.BooleanField(default=False)
    scan_result = models.CharField(max_length=20, blank=True)  # 'clean', 'infected', 'error'
    
    class Meta:
        db_table = 'reports_reportmedia'
        ordering = ['uploaded_at']

    def __str__(self):
        return f"{self.get_media_type_display()} - {self.report}"


class ReportVote(models.Model):
    """Community votes on report usefulness."""
    VOTE_CHOICES = (
        ('helpful', 'Helpful'),
        ('not_helpful', 'Not Helpful'),
    )
    
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    vote = models.CharField(max_length=20, choices=VOTE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reports_reportvote'
        unique_together = ['report', 'user']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.report} ({self.vote})"


class ReportHistory(models.Model):
    """Audit trail for report changes."""
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='history')
    action = models.CharField(max_length=50)  # 'created', 'approved', 'rejected', 'merged', etc.
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reports_reporthistory'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.report} - {self.action}"
