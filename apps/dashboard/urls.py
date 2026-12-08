"""Module for urls.py in the dashboard package."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('leader/', views.leader_dashboard, name='leader_dashboard'),
    
    # Admin Panel
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),
    path('admin-panel/users/<int:pk>/promote/', views.promote_leader, name='promote_leader'),
    path('admin-panel/users/<int:pk>/deactivate/', views.deactivate_user, name='deactivate_user'), 
    path('admin-panel/users/<int:pk>/delete/', views.delete_user, name='delete_user'), 
    path('admin-panel/clubs/', views.admin_clubs, name='admin_clubs'),
    path('admin-panel/clubs/create/', views.admin_create_club, name='admin_create_club'), 
    path('admin-panel/clubs/<int:pk>/edit/', views.admin_edit_club, name='admin_edit_club'), 
    path('admin-panel/clubs/<int:pk>/delete/', views.admin_delete_club, name='admin_delete_club'), 
    path('admin-panel/clubs/<int:pk>/toggle/', views.admin_toggle_club, name='admin_toggle_club'), 
    path('admin-panel/memberships/<int:pk>/approve/', views.admin_approve_membership, name='admin_approve_membership'), 
    path('admin-panel/memberships/<int:pk>/reject/', views.admin_reject_membership, name='admin_reject_membership'), 
    path('admin-panel/events/', views.admin_events_view, name='admin_events'), 
    path('admin-panel/events/create/', views.admin_create_event, name='admin_create_event'), 
    path('admin-panel/events/<int:pk>/edit/', views.admin_edit_event, name='admin_edit_event'), 
    path('admin-panel/events/<int:pk>/delete/', views.admin_delete_event, name='admin_delete_event'), 
    path('admin-panel/events/<int:pk>/toggle/', views.admin_toggle_event, name='admin_toggle_event'), 
    path('admin-panel/events/<int:pk>/notify/', views.admin_send_event_notification, name='admin_send_event_notification'), 
    path('admin-panel/events/<int:event_pk>/attendance/<int:registration_pk>/', views.admin_mark_attended, name='admin_mark_attended'), 
    path('admin-panel/notify/', views.send_global_notification, name='send_global_notification'), 
    path('admin-panel/users/<int:pk>/notify/', views.admin_notify_user, name='admin_notify_user'), 
]
