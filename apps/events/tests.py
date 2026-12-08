"""Module for tests.py in the events package."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.clubs.models import Club, Membership
from apps.events.models import Event, EventRegistration
from apps.users.models import UserProfile

User = get_user_model()


class AttendanceFeatureTests(TestCase):
    """Tests for event attendance tracking."""

    def setUp(self):
        self.leader = User.objects.create_user(username='clubleader_attendance_test', email='leader_attendance@example.com', password='pass12345')
        self.leader.profile.full_name = 'Club Leader'
        self.leader.profile.student_id = 'LEAD-ATT-001'
        self.leader.profile.department = 'CS'
        self.leader.profile.year_of_study = 3
        self.leader.profile.is_club_leader = True
        self.leader.profile.save()

        self.club = Club.objects.create(
            name='Robotics Club Attendance Test',
            slug='robotics-club-attendance-test',
            description='Build robots and compete nationally.',
            short_description='Build robots and compete nationally.',
            category='Technical',
            leader=self.leader,
            is_active=True,
        )

        self.event = Event.objects.create(
            title='Robotics Workshop Attendance Test',
            slug='robotics-workshop-attendance-test',
            club=self.club,
            description='Hands-on workshop with IoT prototyping.',
            event_date=timezone.now() + timedelta(days=3),
            location='Innovation Lab',
            max_participants=20,
            is_open=True,
            is_public=False,
            created_by=self.leader,
        )

        self.student = User.objects.create_user(username='student_attendance_test', email='student_attendance@example.com', password='pass12345')
        self.student.profile.full_name = 'Student One'
        self.student.profile.student_id = 'CS-ATT-011'
        self.student.profile.department = 'CS'
        self.student.profile.year_of_study = 2
        self.student.profile.save()
        Membership.objects.create(student=self.student, club=self.club, status='approved', role='member')
        self.registration = EventRegistration.objects.create(student=self.student, event=self.event, attended=False)

    def test_leader_dashboard_exposes_attendance_action(self):
        self.client.force_login(self.leader)
        response = self.client.get(reverse('leader_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse('event_attendance', args=[self.event.pk]))
        self.assertContains(response, 'Mark Attendance')

    def test_leader_can_mark_attendance_for_registered_student(self):
        self.client.force_login(self.leader)
        response = self.client.post(
            reverse('event_attendance', args=[self.event.pk]),
            {'attended': [str(self.registration.pk)]},
            follow=True,
        )

        self.registration.refresh_from_db()
        self.assertTrue(self.registration.attended)
        self.assertContains(response, 'Attendance updated successfully!')
