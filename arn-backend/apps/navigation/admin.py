from django.contrib import admin
from django.contrib.gis.admin import GeoModelAdmin
from .models import NavigationSession, NavigationInstruction

@admin.register(NavigationSession)
class NavigationSessionAdmin(GeoModelAdmin):
    list_display = ('destination_feature', 'user', 'started_at', 'completed', 'duration_minutes')
    list_filter = ('completed', 'started_at')
    readonly_fields = ('started_at',)

@admin.register(NavigationInstruction)
class NavigationInstructionAdmin(GeoModelAdmin):
    list_display = ('session', 'sequence', 'instruction_text', 'direction')
    list_filter = ('direction',)
