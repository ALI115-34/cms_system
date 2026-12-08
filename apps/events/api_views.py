"""Module for api_views.py in the events package."""
from rest_framework import viewsets, permissions
from .models import Event, EventRegistration
from .serializers import EventSerializer, EventRegistrationSerializer

class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all().select_related('club', 'created_by__profile')
    serializer_class = EventSerializer
    lookup_field = 'slug'

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'create']:
            return [permissions.IsAuthenticated()] # Should check if leader
        return [permissions.AllowAny()]
        """Get permissions."""
    """EventViewSet class."""

class EventRegistrationViewSet(viewsets.ModelViewSet):
    serializer_class = EventRegistrationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return EventRegistration.objects.filter(student=self.request.user)
        """Get queryset."""
    """EventRegistrationViewSet class."""
