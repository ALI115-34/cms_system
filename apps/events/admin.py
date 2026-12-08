"""Module for admin.py in the events package."""
from django.contrib import admin
from .models import Event, EventRegistration

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'club', 'event_date', 'location', 'is_open', 'registered_count')
    list_filter = ('club', 'is_open', 'event_date')
    search_fields = ('title', 'description', 'location')
    prepopulated_fields = {'slug': ('title',)}
    """EventAdmin class."""

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('student', 'event', 'registered_at', 'attended')
    list_filter = ('event', 'attended')
    search_fields = ('student__username', 'student__email', 'event__title')
    """EventRegistrationAdmin class."""
