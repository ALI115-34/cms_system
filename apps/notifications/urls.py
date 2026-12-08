"""Module for urls.py in the notifications package."""
from django.urls import path
from . import views

urlpatterns = [
    path('', views.notification_list, name='notification_list'),
    path('count/', views.notification_count, name='notification_count'),
    path('mark-read/', views.mark_all_read, name='mark_all_read'),
    path('<int:pk>/mark-read/', views.mark_notification_read, name='mark_notification_read'),
    path('<int:pk>/delete/', views.delete_notification, name='delete_notification'), 
    path('delete-all/', views.delete_all_notifications, name='delete_all_notifications'), 
    path('contact/', views.contact_admin, name='contact_admin'), 
    path('<int:pk>/', views.notification_detail, name='notification_detail'),
    path('announcements/create/', views.create_announcement, name='create_announcement'),
]
