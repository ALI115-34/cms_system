"""Module for api_views.py in the clubs package."""
from rest_framework import viewsets, permissions
from .models import Club, Membership
from .serializers import ClubSerializer, MembershipSerializer

class ClubViewSet(viewsets.ModelViewSet):
    """ClubViewSet class."""
    queryset = Club.objects.all().select_related('leader__profile')
    serializer_class = ClubSerializer
    lookup_field = 'slug'

    def get_permissions(self):
        """Get permissions."""
        if self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()] # Should ideally check if leader
        return [permissions.AllowAny()]
        """Get permissions."""
    """ClubViewSet class."""

class MembershipViewSet(viewsets.ModelViewSet):
    """MembershipViewSet class."""
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Get queryset."""
        return Membership.objects.filter(student=self.request.user)
        """Get queryset."""
    """MembershipViewSet class."""
