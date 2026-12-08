"""Module for create_sample_data.py in the UniHive package."""
import os
import django
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth.models import User
from apps.users.models import UserProfile
from apps.clubs.models import Club, Membership
from apps.events.models import Event, EventRegistration
from apps.notifications.models import Announcement

def create_sample_data():
    print("Creating sample data...")

    # 1. Superuser
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser('admin', 'admin@university.edu', 'admin123')
        UserProfile.objects.create(
            user=admin,
            full_name='System Admin',
            student_id='ADM-001',
            department='OTHER',
            year_of_study=4
        )
        print("Admin created.")
    else:
        admin = User.objects.get(username='admin')

    # 2. Test Student
    if not User.objects.filter(username='student1').exists():
        student = User.objects.create_user('student1', 'student@university.edu', 'student123')
        UserProfile.objects.create(
            user=student,
            full_name='Ali Hassan',
            student_id='CS-2022-001',
            department='CS',
            year_of_study=2
        )
        print("Student created.")
    else:
        student = User.objects.get(username='student1')

    # 3. Clubs
    clubs_data = [
        {'name': 'Coding Club', 'category': 'Technical', 'short_description': 'Learn, build, and ship code together', 'max_members': 40},
        {'name': 'Photography Club', 'category': 'Cultural', 'short_description': 'Capture moments, tell stories', 'max_members': 30},
        {'name': 'Sports Club', 'category': 'Sports', 'short_description': 'Stay active, compete, and win', 'max_members': 60},
    ]

    clubs = []
    for data in clubs_data:
        club, created = Club.objects.get_or_create(
            name=data['name'],
            defaults={
                'category': data['category'],
                'short_description': data['short_description'],
                'description': f"Welcome to the {data['name']}. " + data['short_description'] * 5,
                'max_members': data['max_members'],
                'leader': admin
            }
        )
        clubs.append(club)
        if created:
            # Create membership for leader
            Membership.objects.create(student=admin, club=club, status='approved', role='leader')
            print(f"Club '{club.name}' created.")

    # 4. Events
    coding_club = Club.objects.get(name='Coding Club')
    photo_club = Club.objects.get(name='Photography Club')

    events_data = [
        {
            'title': 'Python Workshop',
            'club': coding_club,
            'date': timezone.now() + timedelta(days=14),
            'location': 'CS Lab Room 3',
            'max': 30
        },
        {
            'title': 'Photo Walk',
            'club': photo_club,
            'date': timezone.now() + timedelta(days=7),
            'location': 'University Park',
            'max': 20
        },
    ]

    for data in events_data:
        event, created = Event.objects.get_or_create(
            title=data['title'],
            club=data['club'],
            defaults={
                'event_date': data['date'],
                'location': data['location'],
                'max_participants': data['max'],
                'description': f"Join us for {data['title']}! It's going to be great.",
                'created_by': admin
            }
        )
        if created:
            print(f"Event '{event.title}' created.")

    # 5. Announcement
    Announcement.objects.get_or_create(
        club=coding_club,
        title='Welcome to Coding Club!',
        defaults={
            'content': 'We are excited to have you. Stay tuned for workshops.',
            'posted_by': admin
        }
    )
    print("Announcement created.")

    print("Sample data creation complete!")
    """Create sample data."""

if __name__ == '__main__':
    create_sample_data()
