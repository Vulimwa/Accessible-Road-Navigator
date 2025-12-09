from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MediaUploadViewSet

router = DefaultRouter()
router.register(r'media', MediaUploadViewSet, basename='media')

urlpatterns = [
    path('', include(router.urls)),
]
