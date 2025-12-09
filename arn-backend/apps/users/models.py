from django.db import models
from django.contrib.auth.models import AbstractUser

ROLE_CHOICES = (
    ('anonymous', 'Anonymous User'),
    ('reporter', 'Reporter'),
    ('visually_impaired', 'Visually Impaired User'),
    ('moderator', 'Moderator'),
    ('planner', 'Planner'),
    ('admin', 'Administrator'),
)

class CustomUser(AbstractUser):
    """Extended user model with accessibility roles."""
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='reporter')
    phone_number = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=False)
    accessibility_mode = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'users_customuser'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.email or self.username} ({self.role})"

    def is_moderator(self):
        return self.role == 'moderator'

    def is_planner(self):
        return self.role == 'planner'

    def is_admin_user(self):
        return self.role == 'admin' or self.is_staff


class UserProfile(models.Model):
    """User profile for additional information."""
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    county = models.CharField(max_length=100, blank=True)
    notifications_enabled = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    preferred_language = models.CharField(max_length=5, default='en', choices=[('en', 'English'), ('sw', 'Swahili')])
    reports_count = models.PositiveIntegerField(default=0)
    helpful_votes = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users_userprofile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"Profile of {self.user.username}"


class AuditLog(models.Model):
    """Audit trail for all critical actions."""
    ACTION_CHOICES = (
        ('report_created', 'Report Created'),
        ('report_approved', 'Report Approved'),
        ('report_rejected', 'Report Rejected'),
        ('report_merged', 'Report Merged'),
        ('feature_updated', 'Feature Updated'),
        ('assessment_created', 'Assessment Created'),
        ('user_role_changed', 'User Role Changed'),
        ('export_generated', 'Export Generated'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    target_id = models.PositiveIntegerField(blank=True, null=True)
    target_type = models.CharField(max_length=50, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'users_auditlog'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['action', '-timestamp']),
            models.Index(fields=['user', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.action} by {self.user} at {self.timestamp}"
