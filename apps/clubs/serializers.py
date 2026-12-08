"""Module for serializers.py in the clubs package."""
from rest_framework import serializers
from .models import Club, Membership
from apps.users.serializers import UserSerializer

class ClubSerializer(serializers.ModelSerializer):
    leader = UserSerializer(read_only=True)
    member_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Club
        fields = ['id', 'name', 'slug', 'description', 'short_description', 'logo', 'banner_image', 'category', 'leader', 'is_active', 'max_members', 'member_count', 'created_at']
        """Meta class."""
    """ClubSerializer class."""

class MembershipSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)
    club_name = serializers.CharField(source='club.name', read_only=True)
    
    class Meta:
        model = Membership
        fields = ['id', 'student', 'club', 'club_name', 'status', 'role', 'joined_at']
        """Meta class."""
    """MembershipSerializer class."""
