"""Module for serializers.py in the users package."""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['full_name', 'student_id', 'profile_picture', 'bio', 'department', 'year_of_study', 'is_club_leader']
        """Meta class."""
    """UserProfileSerializer class."""

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'profile']
        """Meta class."""
    """UserSerializer class."""
