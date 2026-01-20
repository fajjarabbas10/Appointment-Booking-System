from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ServiceViewSet, AvailabilityViewSet, BookingViewSet, BlockedTimeViewSet

router = DefaultRouter()
router.register(r'services', ServiceViewSet)
router.register(r'availability', AvailabilityViewSet)
router.register(r'bookings', BookingViewSet)
router.register(r'blocked-times', BlockedTimeViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
