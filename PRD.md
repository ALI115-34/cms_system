MASTER BUILD INSTRUCTIONS
UniHive
College Club Management System
Complete Web Application — Build Instructions for Trae AI

Backend
Django (Python)	Frontend
Bootstrap 5 + JS	Database
SQLite / PostgreSQL

 
▶ INSTRUCTION TO TRAE AI
You are Trae AI. This document is your complete build specification. Read every section carefully before writing any code. Build the application exactly as described — phase by phase. Do not deviate from the tech stack, folder structure, or design system.

How to Start
•	The user will paste this PRD and say: Start building Phase [N]
•	Build exactly what Phase N describes. When complete, say: Phase N complete. Ready for Phase N+1.

If Chat is Interrupted
•	The user will paste this PRD in a new chat and say: Continue from Phase [N]
•	Read the PRD, understand full context, and resume from that phase without repeating earlier work.

 
SECTION 1 — PROJECT CONTEXT
1.1 What the Application Does
UniHive is a web-based platform that automates student club management at a university. It replaces all manual, paper-based club processes with a centralized digital system built using Django (MVT architecture).

1.2 Three User Roles
Role	What They Can Do
Student	Register, login, browse clubs, request to join clubs, register for events, view notifications, manage profile
Club Leader	Everything a Student can do + manage club info, approve/reject member requests, create events, mark attendance, post announcements
Admin (Superuser)	Full system control — manage all users, clubs, events, approve requests, post global announcements, deactivate accounts

1.3 Process Model
This project follows the Waterfall Model: Requirement Analysis → System Design → Implementation → Testing → Deployment. Each phase is completed before the next begins.

 
SECTION 2 — TECH STACK (MANDATORY — DO NOT CHANGE)
Use ONLY the technologies listed below. Do not introduce any other frameworks or libraries EXCEPT AOS (Animate On Scroll) via CDN.

2.1 Backend Stack
Technology	Version & Purpose
Python	3.11+ — Primary programming language
Django	5.x — Main web framework. Routing, views, ORM, auth, admin
Django REST Framework	Latest — JSON API endpoints for AJAX/fetch calls
django-allauth 0.54.x	Use version 0.54.x specifically for settings compatibility in this PRD
django-crispy-forms	Latest — Bootstrap 5 styled forms automatically
crispy-bootstrap5	Latest — Bootstrap 5 template pack for crispy forms
Pillow	Latest — Image processing for profile pictures and club logos
Whitenoise	Latest — Serves static files directly from Django
python-decouple	Latest — Reads SECRET_KEY and config from .env file securely

2.2 Frontend Stack
Technology	Usage
HTML5	Semantic markup — nav, main, section, article, footer
CSS3	Custom styles in static/css/main.css layered on Bootstrap
Bootstrap 5.3	Load via CDN — grid, navbar, cards, modals, badges, alerts, tabs, forms
Bootstrap Icons 1.11	Load via CDN — all icons throughout the app (no Font Awesome)
Poppins (Google Fonts)	Load via CDN — primary font. Weights: 300, 400, 600, 700
JavaScript ES6+	Vanilla JS — AJAX fetch calls, form validation, UI interactions, auto-refresh
AOS (Animate On Scroll)	Load via CDN — scroll-triggered animations using data-aos attributes
jQuery 3.7 (minimal)	Load via CDN — only for Bootstrap modal triggers if needed

2.3 Database
Environment	Database
Development	SQLite — zero config, file-based. File: db.sqlite3
Production (optional)	PostgreSQL — switch by updating DATABASE_URL in .env file

2.4 Architecture
MVT (Model-View-Template): Model = database layer (models.py). View = business logic (views.py). Template = HTML presentation (templates/). All URL routing goes through urls.py files.

2.5 Install All pip Packages Before Starting
pip install django
pip install djangorestframework
pip install django-allauth==0.54.0
pip install pillow
pip install django-crispy-forms
pip install crispy-bootstrap5
pip install whitenoise
pip install python-decouple

 
SECTION 3 — EXACT PROJECT STRUCTURE
Create the Django project with this exact folder and file structure. The project root folder is named college_club_system. Use django-admin startproject config . (note the dot). Create each app with python manage.py startapp <appname>.

college_club_system/                  ← Project root folder
├── manage.py
├── requirements.txt
├── .env                              ← SECRET_KEY, DEBUG, DATABASE_URL
├── .gitignore
├── config/                           ← Django project settings package
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── apps/                             ← All Django apps live here
│   ├── __init__.py                   ← REQUIRED: makes apps/ a Python package
│   ├── users/                        ← User registration, login, profiles
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── forms.py
│   │   └── admin.py
│   ├── clubs/                        ← Club CRUD, membership
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── admin.py
│   ├── events/                       ← Event CRUD, registration, attendance
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── admin.py
│   ├── notifications/                ← Notification + Announcement system
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── utils.py                  ← create_notification() helper
│   └── dashboard/                    ← Dashboard views for all roles
│       ├── views.py
│       └── urls.py
├── templates/                        ← All HTML templates
│   ├── base.html
│   ├── home.html
│   ├── users/
│   │   ├── login.html
│   │   ├── register.html
│   │   └── profile.html
│   ├── clubs/
│   │   ├── club_list.html
│   │   └── club_detail.html
│   ├── events/
│   │   ├── event_list.html
│   │   └── event_detail.html
│   ├── notifications/
│   │   └── notifications.html
│   ├── dashboard/
│   │   ├── student_dashboard.html
│   │   ├── leader_dashboard.html
│   │   └── admin_dashboard.html
│   └── errors/
│       ├── 404.html
│       └── 500.html
├── static/
│   ├── css/
│   │   └── main.css
│   └── js/
│       └── main.js
└── media/                            ← User-uploaded files (auto-created)
    ├── profiles/
    └── clubs/

3.1 Key Settings (config/settings.py)
Configure settings.py with ALL of the following:
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.sites',
    'allauth',
    'allauth.account',
    'crispy_forms',
    'crispy_bootstrap5',
    'rest_framework',
    'apps.users',
    'apps.clubs',
    'apps.events',
    'apps.notifications',
    'apps.dashboard',
]

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

AUTHENTICATION_BACKENDS = ['allauth.account.auth_backends.AuthenticationBackend']
SITE_ID = 1
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'
ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_AUTHENTICATION_METHOD = 'email'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Use this instead of deprecated STATICFILES_STORAGE (Django 5.x)
STORAGES = {
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

 
SECTION 4 — DATABASE MODELS
Create ALL models exactly as defined below. Run makemigrations and migrate after all models are created. Register all models in their respective admin.py files with @admin.register decorator.

4.1 apps/users/models.py — UserProfile
from django.db import models
from django.contrib.auth.models import User

DEPARTMENT_CHOICES = [
    ('CS','Computer Science'),('BUS','Business'),
    ('ENG','Engineering'),('ARTS','Arts'),('SCI','Sciences'),('OTHER','Other'),
]

class UserProfile(models.Model):
    user            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name       = models.CharField(max_length=100)
    student_id      = models.CharField(max_length=20, unique=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio             = models.TextField(blank=True)
    department      = models.CharField(max_length=10, choices=DEPARTMENT_CHOICES)
    year_of_study   = models.IntegerField(choices=[(i,f'Year {i}') for i in range(1,5)])
    is_club_leader  = models.BooleanField(default=False)
    created_at      = models.DateTimeField(auto_now_add=True)

    def __str__(self): return self.full_name

4.2 apps/clubs/models.py — Club & Membership
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid

CATEGORY_CHOICES = [
    ('Technical','Technical'),('Sports','Sports'),('Cultural','Cultural'),
    ('Social','Social'),('Academic','Academic'),('Other','Other'),
]

class Club(models.Model):
    name              = models.CharField(max_length=200, unique=True)
    slug              = models.SlugField(unique=True, blank=True)
    description       = models.TextField()
    short_description = models.CharField(max_length=300)
    logo              = models.ImageField(upload_to='clubs/logos/', blank=True, null=True)
    banner_image      = models.ImageField(upload_to='clubs/banners/', blank=True, null=True)
    category          = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    leader            = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='led_clubs')
    is_active         = models.BooleanField(default=True)
    max_members       = models.IntegerField(default=50)
    created_at        = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)
            self.slug = base if not Club.objects.filter(slug=base).exists() else f'{base}-{uuid.uuid4().hex[:6]}'
        super().save(*args, **kwargs)

    def member_count(self): return self.memberships.filter(status='approved').count()
    def __str__(self): return self.name

class Membership(models.Model):
    STATUS = [('pending','Pending'),('approved','Approved'),('rejected','Rejected')]
    ROLE   = [('member','Member'),('leader','Leader')]
    student   = models.ForeignKey(User, on_delete=models.CASCADE, related_name='memberships')
    club      = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='memberships')
    status    = models.CharField(max_length=10, choices=STATUS, default='pending')
    role      = models.CharField(max_length=10, choices=ROLE, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta: unique_together = ('student', 'club')
    def __str__(self): return f'{self.student} - {self.club} ({self.status})'

4.3 apps/events/models.py — Event & EventRegistration
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from apps.clubs.models import Club
import uuid

class Event(models.Model):
    title            = models.CharField(max_length=200)
    slug             = models.SlugField(unique=True, blank=True)
    club             = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='events')
    description      = models.TextField()
    event_date       = models.DateTimeField()
    location         = models.CharField(max_length=200)
    poster           = models.ImageField(upload_to='events/', blank=True, null=True)
    max_participants = models.IntegerField(default=100)
    is_open          = models.BooleanField(default=True)
    created_by       = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            self.slug = base if not Event.objects.filter(slug=base).exists() else f'{base}-{uuid.uuid4().hex[:6]}'
        super().save(*args, **kwargs)

    def registered_count(self): return self.registrations.count()
    def spots_left(self): return self.max_participants - self.registered_count()
    def is_full(self): return self.registered_count() >= self.max_participants
    def __str__(self): return self.title

class EventRegistration(models.Model):
    student       = models.ForeignKey(User, on_delete=models.CASCADE)
    event         = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    registered_at = models.DateTimeField(auto_now_add=True)
    attended      = models.BooleanField(default=False)

    class Meta: unique_together = ('student', 'event')

4.4 apps/notifications/models.py — Notification & Announcement
from django.db import models
from django.contrib.auth.models import User
from apps.clubs.models import Club

NOTIF_TYPE = [('event','Event'),('announcement','Announcement'),
              ('approval','Approval'),('system','System')]

class Notification(models.Model):
    recipient         = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title             = models.CharField(max_length=200)
    message           = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIF_TYPE, default='system')
    is_read           = models.BooleanField(default=False)
    created_at        = models.DateTimeField(auto_now_add=True)

    class Meta: ordering = ['-created_at']
    def __str__(self): return f'{self.recipient} - {self.title}'

class Announcement(models.Model):
    club       = models.ForeignKey(Club, on_delete=models.CASCADE, null=True, blank=True, related_name='announcements')
    title      = models.CharField(max_length=200)
    content    = models.TextField()
    posted_by  = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    is_pinned  = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta: ordering = ['-is_pinned', '-created_at']
    def __str__(self): return self.title

4.5 apps/notifications/utils.py — Helper Function
from .models import Notification

def create_notification(user, title, message, notif_type='system'):
    Notification.objects.create(
        recipient=user,
        title=title,
        message=message,
        notification_type=notif_type
    )

 
SECTION 5 — ALL URL ROUTES
Configure ALL URLs exactly as listed. config/urls.py must include() all app URL files. Serve media files in development by adding urlpatterns += static(MEDIA_URL, document_root=MEDIA_ROOT).

URL Pattern	View / Purpose
/	home — Landing page (public)
/clubs/	club_list — Club directory (public)
/clubs/<slug:slug>/	club_detail — Club detail page (public)
/clubs/<slug:slug>/join/	club_join — POST: request to join (login required)
/clubs/<slug:slug>/leave/	club_leave — POST: leave club (login required)
/events/	event_list — Event directory (public)
/events/<slug:slug>/	event_detail — Event detail (public)
/events/<slug:slug>/register/	event_register — POST: register for event (login required)
/accounts/	allauth URLs (login, logout, password reset)
/accounts/register/	custom register view
/dashboard/	student_dashboard (login required)
/profile/	profile_view — View and edit own profile (login required)
/notifications/	notification_list (login required)
/notifications/count/	GET JSON {unread_count: N} (login required)
/notifications/mark-read/	POST: mark all as read (login required)
/leader/dashboard/	leader_dashboard (is_club_leader required)
/leader/members/	manage_members (leader required)
/leader/members/<int:pk>/approve/	approve_member POST (leader required)
/leader/members/<int:pk>/reject/	reject_member POST (leader required)
/leader/club/edit/	edit_club (leader required)
/leader/events/create/	create_event (leader required)
/leader/events/<int:pk>/edit/	edit_event (leader required)
/leader/events/<int:pk>/attendance/	event_attendance (leader required)
/leader/announcements/create/	create_announcement (leader required)
/admin-panel/	admin_dashboard (staff required)
/admin-panel/users/	admin_users (staff required)
/admin-panel/users/<int:pk>/promote/	promote_leader (staff required)
/admin-panel/clubs/	admin_clubs (staff required)
/admin-panel/events/	admin_events (staff required)
/admin-panel/announcements/	global_announcements (staff required)
/django-admin/	Django built-in admin (superuser)

 
SECTION 6 — DESIGN SYSTEM
Apply this design system consistently across ALL templates. Create static/css/main.css with all custom styles. Load main.css in base.html after Bootstrap CDN. The UI must look professional, modern, and polished.

6.1 Color Variables (Put in :root in main.css)
:root {
  --primary:        #1A237E;   /* dark navy blue — main brand color */
  --primary-hover:  #1565C0;   /* medium blue — hover states */
  --light-blue:     #E3F2FD;   /* very light blue — card backgrounds */
  --mid-blue:       #BBDEFB;   /* mid blue — table headers, accents */
  --success:        #2E7D32;   /* green — approved, success */
  --warning-custom: #E65100;   /* orange — pending, warnings */
  --danger-custom:  #C62828;   /* red — rejected, delete, errors */
  --dark-text:      #212121;   /* near black — body text */
  --muted-text:     #78909C;   /* blue-gray — secondary text */
  --light-bg:       #F5F5F5;   /* light gray — page background */
  --card-shadow:    0 2px 12px rgba(0,0,0,0.08);
  --card-shadow-hover: 0 8px 24px rgba(26,35,126,0.15);
}

6.2 Bootstrap Overrides (in main.css)
.btn-primary { background-color: var(--primary); border-color: var(--primary); }
.btn-primary:hover { background-color: var(--primary-hover); border-color: var(--primary-hover); }
.navbar { background-color: var(--primary) !important; box-shadow: 0 2px 8px rgba(0,0,0,0.2); }
.navbar-brand { font-weight: 700; font-size: 1.3rem; color: #fff !important; }
.navbar-nav .nav-link { color: rgba(255,255,255,0.85) !important; font-weight: 500; }
.navbar-nav .nav-link:hover { color: #fff !important; }
.card { border: none; box-shadow: var(--card-shadow); border-radius: 12px; transition: transform 0.2s ease, box-shadow 0.2s ease; }
.card:hover { transform: translateY(-4px); box-shadow: var(--card-shadow-hover); }
body { background-color: var(--light-bg); font-family: 'Poppins', sans-serif; color: var(--dark-text); }
h1, h2, h3 { font-weight: 700; color: var(--primary); }
.badge-approved { background-color: var(--success); }
.badge-pending  { background-color: var(--warning-custom); }
.badge-rejected { background-color: var(--danger-custom); }
.hero { background: linear-gradient(135deg, var(--primary) 0%, var(--primary-hover) 100%); }
.stat-card { background: #fff; border-radius: 12px; padding: 1.5rem; box-shadow: var(--card-shadow); }
.stat-card .stat-number { font-size: 2rem; font-weight: 700; color: var(--primary); }
.form-control:focus { border-color: var(--primary-hover); box-shadow: 0 0 0 0.2rem rgba(21,101,192,0.2); }

6.3 base.html CDN Links (Head Section)
<!-- Google Fonts: Poppins -->
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap" rel="stylesheet">
<!-- Bootstrap 5.3 CSS -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<!-- Bootstrap Icons 1.11 -->
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
<!-- AOS Animate On Scroll -->
<link href="https://unpkg.com/aos@2.3.4/dist/aos.css" rel="stylesheet">
<!-- Custom CSS -->
<link href="{% static 'css/main.css' %}" rel="stylesheet">

<!-- At end of body -->
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
<script src="https://unpkg.com/aos@2.3.4/dist/aos.js"></script>
<script>AOS.init({ duration: 700, once: true });</script>
<script src="{% static 'js/main.js' %}"></script>

6.4 Navbar Requirements (in base.html)
•	Brand logo/name on left — links to / for guests, /dashboard/ for logged-in users
•	Nav links: Home, Clubs, Events — always visible
•	If user is logged in: Dashboard link + user avatar dropdown (Profile, Logout)
•	Notification bell icon (bi-bell-fill) with unread count badge — visible when logged in
•	If user is not logged in: Login and Register buttons
•	Hamburger collapse on mobile using Bootstrap navbar-toggler

6.5 Django Messages Toasts (in base.html)
{% if messages %}
  <div class="position-fixed top-0 end-0 p-3" style="z-index:1100">
    {% for message in messages %}
    <div class="toast align-items-center text-bg-{{ message.tags }} border-0 show mb-2" role="alert">
      <div class="d-flex">
        <div class="toast-body">{{ message }}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>
    {% endfor %}
  </div>
  <script>
    document.querySelectorAll('.toast').forEach(t => {
      setTimeout(() => new bootstrap.Toast(t).hide(), 4000);
    });
  </script>
{% endif %}

 
SECTION 7 — ALL PAGES — DETAILED REQUIREMENTS
Build every page listed below. Each must extend base.html. All pages must be fully responsive using Bootstrap 5 grid. Add data-aos='fade-up' to major sections for scroll animations.

PAGE 1 — Landing Page | / | home.html
Only shown to NON-logged-in users. Logged-in users redirect to /dashboard/
•	HERO SECTION: Full-width hero div, class='hero text-white py-5'. Large heading 'Discover. Join. Lead.' (3rem bold), subtitle 'Your college life, organized.', two buttons: btn-light (Register Now → /accounts/register/) and btn-outline-light (Browse Clubs → /clubs/). AOS fade-in.
•	STATS BAR: Dark background strip. 3 columns with live DB counts: Total Active Clubs (Club.objects.count()), Total Students (User.objects.count()), Total Events (Event.objects.count()).
•	FEATURED CLUBS: 3 newest active club cards. Each: club logo, name, category badge, short_description, member count, 'View Club' button → /clubs/<slug>/. Add data-aos='fade-up' with staggered delays.
•	UPCOMING EVENTS: 3 next events where event_date > now. Each card: poster or default image, title, date (Mon DD YYYY), club name, location, 'View Event' link.
•	HOW IT WORKS: 3 Bootstrap cards (h-100). Step 1: bi-person-plus-fill, 'Create Account'. Step 2: bi-search, 'Find Your Club'. Step 3: bi-calendar-check, 'Attend Events'.
•	FOOTER: Dark background. Left: App name + tagline. Center: Quick links (Home, Clubs, Events). Right: Copyright text.

PAGE 2 — Club Directory | /clubs/ | clubs/club_list.html
•	Page heading 'Explore Clubs' with breadcrumb navigation.
•	SEARCH BAR: Text input with search icon. Submit via GET ?q=. Filter clubs where name__icontains=q OR description__icontains=q.
•	CATEGORY FILTER: Bootstrap nav-pills — All, Technical, Sports, Cultural, Social, Academic. Filter via GET ?category=. Active pill highlights selected.
•	CLUB GRID: Bootstrap row g-4. Each card (col-md-4): circular logo (60x60px), club name, category badge, short_description, member count with bi-people icon, 'View Details' btn-primary. data-aos with staggered delay.
•	PAGINATION: Django Paginator — 9 clubs per page. Page numbers at bottom.
•	Empty state: 'No clubs found' message with illustration if no results.

PAGE 3 — Club Detail | /clubs/<slug>/ | clubs/club_detail.html
•	BANNER: Full-width banner image or gradient fallback. Club logo overlaid as circular image (80x80px white border).
•	CLUB INFO: Club name (h2), category badge, description, created date.
•	STATS ROW: 3 stat cards — Members count, Events count, Founded year. Each with icon.
•	JOIN BUTTON: Conditional — not logged in: 'Login to Join'; pending: btn-warning disabled 'Request Sent'; approved member: btn-outline-danger 'Leave Club' POST /leave/; not member: btn-primary 'Join Club' POST /join/.
•	UPCOMING EVENTS: Max 3 event cards from this club (event_date > now). 'View All Events' link.
•	ANNOUNCEMENTS: Last 3 announcements. Each: title, excerpt (first 150 chars), posted by, date.
•	MEMBERS: Circular avatars (40x40px) for approved members. Max 12 shown, then '+X more'.

PAGE 4 — Event Directory | /events/ | events/event_list.html
•	FILTER TABS: Bootstrap nav-tabs — Upcoming (event_date > now), Past (event_date < now).
•	CLUB FILTER: Dropdown to filter by club.
•	EVENT CARDS: Horizontal layout — poster left (col-3), details right (col-9). Large date box (day + month in primary color), title, club name with logo, location with bi-geo-alt, registered_count/max as 'X/Y registered', 'View Event' button.
•	If event full: 'Full' badge in red. If < 10 spots: 'Only X spots left!' in orange.

PAGE 5 — Event Detail | /events/<slug>/ | events/event_detail.html
•	HERO: Full event poster (or gradient fallback), event title overlaid.
•	DETAILS ROW: Date/Time (bi-calendar), Location (bi-geo-alt), Organized by [Club Name] with logo, Created by [leader name].
•	DESCRIPTION: Full event description in a card.
•	PARTICIPATION BAR: Bootstrap progress bar showing spots used. Green < 50%, orange 50-80%, red > 80%.
•	REGISTER BUTTON: Conditional — not logged in: 'Login to Register'; registered: btn-success disabled 'Registered ✓'; full: btn-secondary disabled 'Event Full'; closed: btn-secondary disabled 'Registration Closed'; else: btn-primary 'Register Now' POST /events/<slug>/register/.

PAGE 6 — Login | /accounts/login/ | users/login.html
•	Full-page layout: hero gradient left half, white card right half on desktop, centered card on mobile.
•	Card: App logo/name, 'Welcome Back', Email field, Password field (crispy forms), Remember me checkbox, btn-primary 'Login', Forgot Password link, Register link.

PAGE 7 — Register | /accounts/register/ | users/register.html
•	Fields: Full Name, Student ID, Email, Department (select), Year of Study (select 1-4), Profile Picture (file upload), Password, Confirm Password.
•	Validation: student_id unique, passwords match, email unique.
•	On success: create User + UserProfile in one transaction. Auto-login. Redirect /dashboard/. Show success toast.

PAGE 8 — Student Dashboard | /dashboard/ | dashboard/student_dashboard.html
•	WELCOME HEADER: 'Welcome back, [full_name]!' with profile picture thumbnail.
•	STATS ROW: 4 stat cards — My Clubs (approved memberships count), Events Attended (attended=True count), Upcoming Events (registered future events count), Unread Notifications. Each with icon and colored left border.
•	MY CLUBS: Horizontal scrolling row of joined club cards with name, logo, category badge, 'View' button.
•	UPCOMING EVENTS: Next 3 registered events. Title, date, club name, location, 'View' button.
•	RECENT NOTIFICATIONS: Last 5 notifications. Type icon, title, message excerpt, time ago (timesince tag). Unread = light blue background. 'View All' link.
•	PENDING REQUESTS: If student has pending memberships, show yellow info card listing club names.

PAGE 9 — My Profile | /profile/ | users/profile.html
•	PROFILE HEADER: Circular profile picture (120x120px), full name (h2), student ID, department, year of study, bio.
•	EDIT BUTTON: Toggle between view/edit mode via JavaScript class toggle. Edit form shows all editable fields (crispy forms). Save POSTs to same URL.
•	ACTIVITY TABS: Bootstrap nav-tabs — My Clubs (table of clubs + status), My Events (table of events + attended status), Announcements (list from user's clubs).

PAGE 10 — Notifications | /notifications/ | notifications/notifications.html
•	FILTER TABS: All, Unread, Events, Announcements, Approvals — filter via GET ?type=.
•	NOTIFICATION LIST: list-group-item. Unread = bg-light-blue + blue dot. Each: type icon, bold title, message, time ago (right-aligned muted). Click marks as read.
•	MARK ALL READ: Button top right. POST /notifications/mark-read/. Redirect with success message.

PAGE 11 — Leader Dashboard | /leader/dashboard/ | dashboard/leader_dashboard.html
•	ACCESS CONTROL: If request.user.profile.is_club_leader is False, redirect to /dashboard/ with error.
•	MY CLUB CARD: Club logo, name, category, member count, events count.
•	PENDING REQUESTS: Table of pending Memberships for leader's club. Each row: student name, student ID, department, join date, Approve button, Reject button.
•	QUICK STATS: Members count, Upcoming Events, Total Events ever.
•	QUICK ACTIONS: Buttons — Create Event, Post Announcement, View Members, Edit Club Info.

PAGE 12 — Manage Members | /leader/members/ | dashboard/manage_members.html
•	Full table: Student Name, Student ID, Department, Year, Date Joined, Status badge, Actions.
•	Status badges: Approved = green, Pending = orange, Rejected = red.
•	Actions: Pending — Approve + Reject buttons. Approved — Remove Member with confirmation modal.
•	Search input to filter by name or student ID.

PAGE 13 — Create/Edit Event | /leader/events/create/ and edit/ | dashboard/event_form.html
•	Form fields: Title, Description, Event Date, Event Time, Location, Max Participants, Poster (file upload).
•	LIVE PREVIEW: Right column preview card updates as user types (JavaScript input listeners).
•	For edit: pre-fill with existing data. Show current poster with option to replace.
•	On save: redirect /leader/dashboard/ with success toast.

PAGE 14 — Event Attendance | /leader/events/<pk>/attendance/ | dashboard/attendance.html
•	EVENT HEADER: Event title, date, registered count.
•	ATTENDANCE PROGRESS: Progress bar showing attended / total registered as percentage.
•	ATTENDANCE TABLE: Profile picture, name, student ID, checkbox 'Attended'. Pre-checked if attended=True.
•	SAVE BUTTON: POST form saves all checkboxes. Success toast on save.

PAGE 15 — Post Announcement | /leader/announcements/create/ | dashboard/announcement_form.html
•	Form: Title, Content (large textarea), Pin to Top (checkbox).
•	LIVE PREVIEW: Formatted preview updates as user types.
•	On save: create Announcement linked to leader's club. Call create_notification() for all approved members. Redirect with success toast.

PAGE 16 — Admin Dashboard | /admin-panel/ | dashboard/admin_dashboard.html
•	ACCESS CONTROL: if not request.user.is_staff: redirect with error.
•	SYSTEM STATS: 4 large stat cards — Total Users, Total Clubs, Total Events, Pending Requests. Each with icon and color.
•	RECENT USERS: Last 5 registered users — profile picture, name, email, join date.
•	QUICK ACTIONS: Buttons to Manage Users, Manage Clubs, Manage Events, Post Global Announcement.

PAGE 17 — Admin Manage Users | /admin-panel/users/ | dashboard/admin_users.html
•	SEARCH + FILTER: Search by name/email. Filter by department and year.
•	USERS TABLE: Profile pic, Full Name, Email, Student ID, Department, Role badge, Active status, Actions.
•	ACTIONS: Promote to Leader (POST sets is_club_leader=True), Demote, Deactivate (sets user.is_active=False).

PAGE 18 — Admin Manage Clubs | /admin-panel/clubs/ | dashboard/admin_clubs.html
•	TABLE: Club logo, Name, Category, Leader, Member count, Active status, Actions.
•	ACTIONS: Edit (link to form), Activate/Deactivate (toggle is_active), Delete (confirmation modal).
•	CREATE CLUB BUTTON: Form with all Club model fields.

PAGE 19 — Global Announcements | /admin-panel/announcements/ | dashboard/admin_announcements.html
•	CREATE FORM: Title, Content. On save: create Announcement (club=None). Create Notification for ALL active users.
•	PAST ANNOUNCEMENTS: List of global announcements (club is null) with edit/delete.

PAGE 20 — Error Pages
•	templates/errors/404.html — 'Page Not Found', big 404 text, 'Go Home' button.
•	templates/errors/500.html — 'Server Error', big 500 text, 'Go Home' button.
•	Register in settings.py: handler404 = 'config.views.custom_404', handler500 = 'config.views.custom_500'

 
SECTION 8 — JAVASCRIPT REQUIREMENTS
Create static/js/main.js and include ALL of the following. Load at bottom of base.html body.

8.1 Notification Badge Auto-Refresh
function refreshNotifCount() {
  fetch('/notifications/count/')
    .then(r => r.json())
    .then(data => {
      const badge = document.getElementById('notif-badge');
      if (badge) {
        badge.textContent = data.unread_count;
        badge.style.display = data.unread_count > 0 ? 'inline' : 'none';
      }
    })
    .catch(() => {});  // silent fail
}
if (document.getElementById('notif-badge')) {
  refreshNotifCount();
  setInterval(refreshNotifCount, 30000);
}

8.2 Profile Edit Toggle
const editBtn = document.getElementById('edit-profile-btn');
const viewMode = document.getElementById('profile-view');
const editMode = document.getElementById('profile-edit');
if (editBtn) {
  editBtn.addEventListener('click', () => {
    viewMode.style.display = 'none';
    editMode.style.display = 'block';
  });
}

8.3 Event Form Live Preview
const titleInput = document.getElementById('id_title');
const previewTitle = document.getElementById('preview-title');
if (titleInput && previewTitle) {
  titleInput.addEventListener('input', () => {
    previewTitle.textContent = titleInput.value || 'Event Title';
  });
}

 
SECTION 9 — KEY VIEWS LOGIC
Implement all views with the exact logic below. Use @login_required for all protected views. Use function-based views (FBV). Use Django messages framework for all success/error feedback.

9.1 Register View
# apps/users/views.py
from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .models import UserProfile

def register_view(request):
    if request.method == 'POST':
        # Get all form fields from POST data
        # Validate: passwords match, email unique, student_id unique
        # Create User object, then UserProfile in same transaction
        # Auto-login: login(request, user)
        # messages.success(request, 'Welcome! Your account was created.')
        # return redirect('/dashboard/')
    return render(request, 'users/register.html', {'form': RegisterForm()})

9.2 Club Join/Leave Views
@login_required
def club_join(request, slug):
    club = get_object_or_404(Club, slug=slug, is_active=True)
    membership, created = Membership.objects.get_or_create(
        student=request.user, club=club, defaults={'status': 'pending'}
    )
    if created:
        messages.success(request, f'Join request sent to {club.name}!')
    else:
        messages.info(request, 'You already have a request for this club.')
    return redirect('club_detail', slug=slug)

@login_required
def club_leave(request, slug):
    club = get_object_or_404(Club, slug=slug)
    Membership.objects.filter(student=request.user, club=club).delete()
    messages.success(request, f'You have left {club.name}.')
    return redirect('club_detail', slug=slug)

9.3 Approve/Reject Member Views
@login_required
def approve_member(request, pk):
    if not request.user.profile.is_club_leader: return redirect('/dashboard/')
    membership = get_object_or_404(Membership, pk=pk)
    membership.status = 'approved'
    membership.save()
    create_notification(membership.student, 'Membership Approved',
        f'Your request to join {membership.club.name} has been approved!', 'approval')
    messages.success(request, 'Member approved.')
    return redirect('/leader/members/')

@login_required
def reject_member(request, pk):
    if not request.user.profile.is_club_leader: return redirect('/dashboard/')
    membership = get_object_or_404(Membership, pk=pk)
    membership.status = 'rejected'
    membership.save()
    create_notification(membership.student, 'Membership Update',
        f'Your request to join {membership.club.name} was not approved.', 'approval')
    messages.info(request, 'Member request rejected.')
    return redirect('/leader/members/')

9.4 Notification Count API View
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

@login_required
def notification_count(request):
    count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'unread_count': count})

9.5 Event Register View
@login_required
def event_register(request, slug):
    event = get_object_or_404(Event, slug=slug)
    if event.is_full():
        messages.error(request, 'This event is full.')
        return redirect('event_detail', slug=slug)
    reg, created = EventRegistration.objects.get_or_create(
        student=request.user, event=event
    )
    if created:
        create_notification(request.user, 'Event Registration Confirmed',
            f'You are registered for {event.title} on {event.event_date.strftime("%b %d, %Y")}', 'event')
        messages.success(request, f'Successfully registered for {event.title}!')
    else:
        messages.info(request, 'You are already registered for this event.')
    return redirect('event_detail', slug=slug)

 
SECTION 10 — BUILD PHASES
Build this application in 5 phases, in order. The user will say 'Start Phase N'. Complete each phase fully before moving on. After each phase say: 'Phase N complete. Ready for Phase N+1.'

PHASE 1 — Project Setup + Authentication
•	Run: django-admin startproject config . then create all apps inside apps/ folder
•	Create apps/__init__.py to make apps/ a Python package
•	Configure settings.py fully (INSTALLED_APPS, crispy forms, allauth 0.54.x, media, whitenoise STORAGES key, decouple)
•	Create UserProfile model (Section 4.1). Run makemigrations + migrate
•	Create Registration form and view (Section 9.1). URL: /accounts/register/
•	Configure allauth for login/logout. Set LOGIN_REDIRECT_URL = '/dashboard/'
•	Create base.html with ALL CDN links (Section 6.3), navbar (Section 6.4), toast messages (Section 6.5)
•	Create static/css/main.css with all variables and Bootstrap overrides (Section 6.1 + 6.2)
•	Create static/js/main.js with notification polling (Section 8.1)
•	Create basic /dashboard/ view and template (placeholder)
•	TEST: Register a user, login, logout. Navbar shows correct links.

PHASE 2 — Club Module
•	Create Club and Membership models (Section 4.2). Migrate.
•	Register Club and Membership in clubs/admin.py
•	Build club_list view + template: search, category filter, paginated cards (Page 2)
•	Build club_detail view + template: banner, stats, conditional join button, events, announcements, members (Page 3)
•	Build club_join and club_leave views (Section 9.2)
•	Build leader views: manage_members (Page 12), approve_member + reject_member (Section 9.3), edit_club
•	Add permission check for leader views: redirect non-leaders to /dashboard/
•	TEST: Create a club via Django admin, join as student, approve as leader.

PHASE 3 — Event Module
•	Create Event and EventRegistration models (Section 4.3). Migrate.
•	Register in events/admin.py
•	Build event_list view + template with tabs and filters (Page 4)
•	Build event_detail view + template with poster, details, participation bar, conditional register button (Page 5)
•	Build event_register view (Section 9.5)
•	Build leader event views: create_event + edit_event (Page 13), event_attendance (Page 14)
•	TEST: Create an event, register as student, mark attendance as leader.

PHASE 4 — Notifications + Announcements + Full Dashboards
•	Create Notification and Announcement models (Section 4.4). Create utils.py helper (Section 4.5). Migrate.
•	Build notification_list view + template with filter tabs (Page 10)
•	Build notification_count API view (Section 9.4). Ensure main.js polls it every 30s.
•	Build mark_all_read view
•	Wire up notifications in: approve_member, reject_member, event_register, create_announcement
•	Build COMPLETE student dashboard (Page 8) — all 6 sections with real DB data
•	Build leader dashboard (Page 11)
•	Build create_announcement view (Page 15)
•	Build FULL admin panel: admin_dashboard (Page 16), admin_users (Page 17), admin_clubs (Page 18), global_announcements (Page 19)
•	TEST: Post announcement, verify all club members receive notification. Admin panel shows correct stats.

PHASE 5 — Landing Page + Profile + Polish
•	Build complete home.html landing page (Page 1) — hero, stats bar (real DB data), featured clubs, upcoming events, how it works, footer.
•	Add redirect in home view: if request.user.is_authenticated: redirect to /dashboard/
•	Build profile view and template (Page 9) — view mode, edit mode toggle, activity tabs
•	Add profile edit logic: POST saves UserProfile fields, show success toast
•	Create 404.html and 500.html (Page 20). Register error handlers in settings.py
•	Complete main.js — event form preview (Section 8.3), profile toggle (Section 8.2)
•	Final CSS polish — hover effects, transitions, responsive breakpoints
•	Run: python manage.py createsuperuser. Create sample data (Section 11) via Django admin
•	FINAL TEST: Complete full user journey for all 3 roles (student, leader, admin)

 
SECTION 11 — SAMPLE DATA TO CREATE
After Phase 5 is complete, create this sample data via Django admin so the app looks populated for demonstration.

Data Type	Details
Superuser	Username: admin | Email: admin@university.edu | Password: admin123
Club 1	Name: Coding Club | Category: Technical | Short desc: 'Learn, build, and ship code together' | Max Members: 40
Club 2	Name: Photography Club | Category: Cultural | Short desc: 'Capture moments, tell stories' | Max Members: 30
Club 3	Name: Sports Club | Category: Sports | Short desc: 'Stay active, compete, and win' | Max Members: 60
Event 1	Title: Python Workshop | Club: Coding Club | Date: 2 weeks from today | Location: CS Lab Room 3 | Max: 30
Event 2	Title: Photo Walk | Club: Photography Club | Date: 1 week from today | Location: University Park | Max: 20
Test Student	Username: student1 | Email: student@university.edu | Full Name: Ali Hassan | Student ID: CS-2022-001
Announcement 1	Club: Coding Club | Title: Welcome to Coding Club! | Content: We are excited to have you. Stay tuned for workshops.

 
SECTION 12 — FINAL VERIFICATION CHECKLIST
Before declaring the project complete, verify every item below. Every item must pass. If anything fails, fix it before proceeding.

Authentication & Users
•	New user can register with all required fields including profile picture upload
•	Login with correct credentials redirects to /dashboard/
•	Login with wrong password shows error message
•	Logged-in user sees correct navbar (bell icon, avatar dropdown)
•	Logout redirects to /

Clubs
•	Club directory shows all clubs with search and category filter working
•	Student can request to join a club — button shows 'Request Sent'
•	Club leader can approve request — student button becomes 'Leave Club'
•	Club leader can reject request
•	Student can leave a club
•	Club detail page shows correct member count, events, announcements

Events
•	Event directory shows upcoming/past tabs with correct events
•	Student can register for an event — button shows 'Registered ✓'
•	Registration blocked when event is full
•	Club leader can create a new event — appears in event list
•	Club leader can mark attendance — attended field updates

Notifications
•	Navbar bell badge shows unread count
•	Badge updates without page refresh (JS polling every 30s)
•	Notification created when membership approved
•	Notification created when event registration confirmed
•	Notification created when announcement posted
•	'Mark all read' clears the badge to 0

Admin Panel
•	Non-staff user cannot access /admin-panel/ (redirected)
•	Admin can view all users, clubs, events
•	Admin can promote student to club leader
•	Admin can post a global announcement — all users receive notification

Design & Responsiveness
•	Landing page hero, stats, featured clubs, events all render correctly
•	All pages use Poppins font
•	AOS animations trigger on scroll on landing page
•	All pages look correct at 375px mobile width
•	Navbar collapses to hamburger on mobile
•	Toast messages appear for all success/error actions


END OF MASTER BUILD INSTRUCTIONS
UniHive — College Club Management System  |  Django + Bootstrap 5 + SQLite  |  MVT Architecture  |  v2.0
