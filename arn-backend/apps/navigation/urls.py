from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import NavigationViewSet

router = DefaultRouter()
router.register(r'navigation', NavigationViewSet, basename='navigation')

urlpatterns = [
    *router.urls,
]
