"""Module for urls.py in the events package."""
from django.urls import path
from .views import (
    event_list, event_detail, event_register, 
    create_event, edit_event, event_attendance
)

urlpatterns = [
    # Leader URLs should stay explicit before the generic event slug route.
    path('leader/create/', create_event, name='create_event'),
    path('leader/<int:pk>/edit/', edit_event, name='edit_event'),
    path('leader/<int:pk>/attendance/', event_attendance, name='event_attendance'),

    path('', event_list, name='event_list'),
    path('<slug:slug>/', event_detail, name='event_detail'),
    path('<slug:slug>/register/', event_register, name='event_register'),
]
