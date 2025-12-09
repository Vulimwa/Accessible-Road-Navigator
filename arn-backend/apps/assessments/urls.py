from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AccessibilityAssessmentViewSet

router = DefaultRouter()
router.register(r'assessments', AccessibilityAssessmentViewSet, basename='assessment')

urlpatterns = [
    path('', include(router.urls)),
]
