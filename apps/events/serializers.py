"""Module for serializers.py in the events package."""
from rest_framework import serializers
from .models import Event, EventRegistration
from apps.clubs.serializers import ClubSerializer
from apps.users.serializers import UserSerializer

class EventSerializer(serializers.ModelSerializer):
    club = ClubSerializer(read_only=True)
    created_by = UserSerializer(read_only=True)
    registered_count = serializers.IntegerField(read_only=True)
    spots_left = serializers.IntegerField(read_only=True)
    is_full = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Event
        fields = ['id', 'title', 'slug', 'club', 'description', 'event_date', 'location', 'poster', 'max_participants', 'is_open', 'created_by', 'created_at', 'registered_count', 'spots_left', 'is_full']
        """Meta class."""
    """EventSerializer class."""

class EventRegistrationSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)
    event_title = serializers.CharField(source='event.title', read_only=True)
    
    class Meta:
        model = EventRegistration
        fields = ['id', 'student', 'event', 'event_title', 'registered_at', 'attended']
        """Meta class."""
    """EventRegistrationSerializer class."""
