"""Module for api_urls.py in the config package."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.users.api_views import UserViewSet, ProfileViewSet
from apps.clubs.api_views import ClubViewSet, MembershipViewSet
from apps.events.api_views import EventViewSet, EventRegistrationViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='api-users')
router.register(r'profile', ProfileViewSet, basename='api-profile')
router.register(r'clubs', ClubViewSet, basename='api-clubs')
router.register(r'memberships', MembershipViewSet, basename='api-memberships')
router.register(r'events', EventViewSet, basename='api-events')
router.register(r'registrations', EventRegistrationViewSet, basename='api-registrations')

urlpatterns = [
    path('', include(router.urls)),
]
