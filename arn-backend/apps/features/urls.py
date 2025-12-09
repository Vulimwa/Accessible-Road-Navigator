from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import InfrastructureFeatureViewSet

router = DefaultRouter()
router.register(r'features', InfrastructureFeatureViewSet, basename='feature')

urlpatterns = [
    path('', include(router.urls)),
]
