"""Module for urls.py in the clubs package."""
from django.urls import path
from .views import (
    club_list, club_detail, club_join, club_leave, 
    approve_member, reject_member, manage_members, edit_club, remove_member,
    club_search_api
)

urlpatterns = [
    path('', club_list, name='club_list'),
    path('search-json/', club_search_api, name='club_search_api'),
    path('<slug:slug>/', club_detail, name='club_detail'),
    path('<slug:slug>/join/', club_join, name='club_join'),
    path('<slug:slug>/leave/', club_leave, name='club_leave'),
    
    # Leader URLs
    path('leader/members/', manage_members, name='manage_members'),
    path('leader/members/<int:pk>/approve/', approve_member, name='approve_member'),
    path('leader/members/<int:pk>/reject/', reject_member, name='reject_member'),
    path('leader/members/<int:pk>/remove/', remove_member, name='remove_member'),
    path('leader/edit/', edit_club, name='edit_club'),
]
