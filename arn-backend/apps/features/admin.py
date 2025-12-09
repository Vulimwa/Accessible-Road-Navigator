from django.contrib import admin
from django.contrib.gis.admin import GeoModelAdmin
from .models import InfrastructureFeature, FeaturePhoto, FeatureRating, FeatureUpdateLog

@admin.register(InfrastructureFeature)
class InfrastructureFeatureAdmin(GeoModelAdmin):
    list_display = ('name', 'feature_type', 'status', 'county', 'verified', 'accessibility_score')
    list_filter = ('feature_type', 'status', 'verified', 'county')
    search_fields = ('name', 'street_address', 'area_landmark')
    readonly_fields = ('created_at', 'updated_at', 'accessibility_score')

@admin.register(FeaturePhoto)
class FeaturePhotoAdmin(admin.ModelAdmin):
    list_display = ('feature', 'uploaded_at', 'helpful_votes', 'quality_rating')
    list_filter = ('uploaded_at', 'quality_rating')
    search_fields = ('feature__name', 'description')

@admin.register(FeatureRating)
class FeatureRatingAdmin(admin.ModelAdmin):
    list_display = ('feature', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('feature__name', 'user__username')

@admin.register(FeatureUpdateLog)
class FeatureUpdateLogAdmin(admin.ModelAdmin):
    list_display = ('feature', 'field_name', 'updated_by', 'timestamp')
    list_filter = ('field_name', 'timestamp')
    readonly_fields = ('timestamp',)
