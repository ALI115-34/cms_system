-- ============================================================================
-- UniHive - College Club Management System
-- Complete SQLite3 Database Schema
-- ============================================================================
-- Compatible with: SQLite 3.x (tested on Python sqlite3 / SQLite 3.45+)
-- Project Alignment: Matches Django models in apps/users, apps/clubs,
--                    apps/events, apps/notifications, and auth_user.
-- Execution Order:
--   1. SQLite PRAGMA settings
--   2. auth_user (Core identity & role flags)
--   3. users_userprofile (1:1 with auth_user)
--   4. clubs_club (N:1 leader -> auth_user)
--   5. clubs_membership (M:N bridge: auth_user <-> clubs_club)
--   6. events_event (N:1 club -> clubs_club, N:1 created_by -> auth_user)
--   7. events_eventregistration (M:N bridge: auth_user <-> events_event)
--   8. notifications_notification (N:1 recipient -> auth_user)
--   9. notifications_announcement (optional N:1 club -> clubs_club, N:1 posted_by -> auth_user)
--  10. Performance Indexes
--  11. Integrity Triggers (capacity enforcement)
-- ============================================================================

PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;

BEGIN TRANSACTION;

-- ----------------------------------------------------------------------------
-- 1. auth_user
-- Core authentication & authorization entity (Django User model compatible).
-- Roles:
--   - Student:     is_staff = 0, is_superuser = 0, users_userprofile.is_club_leader = 0
--   - Club Leader: is_staff = 0, users_userprofile.is_club_leader = 1
--   - Admin:       is_staff = 1 (and/or is_superuser = 1)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS auth_user (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    password     TEXT    NOT NULL CHECK (length(password) <= 128),
    last_login   TEXT    NULL,
    is_superuser INTEGER NOT NULL DEFAULT 0 CHECK (is_superuser IN (0, 1)),
    username     TEXT    NOT NULL UNIQUE CHECK (length(trim(username)) > 0 AND length(username) <= 150),
    first_name   TEXT    NOT NULL DEFAULT '' CHECK (length(first_name) <= 150),
    last_name    TEXT    NOT NULL DEFAULT '' CHECK (length(last_name) <= 150),
    email        TEXT    NOT NULL DEFAULT '' CHECK (length(email) <= 254),
    is_staff     INTEGER NOT NULL DEFAULT 0 CHECK (is_staff IN (0, 1)),
    is_active    INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    date_joined  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now'))
);

-- ----------------------------------------------------------------------------
-- 2. users_userprofile
-- One-to-One extension of auth_user for academic and club-leader metadata.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users_userprofile (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL UNIQUE,
    full_name       TEXT    NOT NULL CHECK (length(trim(full_name)) > 0 AND length(full_name) <= 100),
    student_id      TEXT    NOT NULL UNIQUE CHECK (length(trim(student_id)) > 0 AND length(student_id) <= 20),
    profile_picture TEXT    NULL DEFAULT '' CHECK (profile_picture IS NULL OR length(profile_picture) <= 100),
    bio             TEXT    NOT NULL DEFAULT '',
    department      TEXT    NOT NULL DEFAULT 'CS'
                            CHECK (department IN ('CS', 'BUS', 'ENG', 'ARTS', 'SCI', 'OTHER')),
    year_of_study   INTEGER NOT NULL DEFAULT 1 CHECK (year_of_study BETWEEN 1 AND 4),
    is_club_leader  INTEGER NOT NULL DEFAULT 0 CHECK (is_club_leader IN (0, 1)),
    created_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT fk_userprofile_user
        FOREIGN KEY (user_id) REFERENCES auth_user (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 3. clubs_club
-- Student clubs/organizations. Each club may have one assigned leader.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clubs_club (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT    NOT NULL UNIQUE CHECK (length(trim(name)) > 0 AND length(name) <= 200),
    slug              TEXT    NOT NULL UNIQUE CHECK (length(trim(slug)) > 0 AND length(slug) <= 50),
    description       TEXT    NOT NULL CHECK (length(trim(description)) > 0),
    short_description TEXT    NOT NULL CHECK (length(short_description) <= 300),
    logo              TEXT    NULL DEFAULT '' CHECK (logo IS NULL OR length(logo) <= 100),
    banner_image      TEXT    NULL DEFAULT '' CHECK (banner_image IS NULL OR length(banner_image) <= 100),
    category          TEXT    NOT NULL DEFAULT 'Other'
                              CHECK (category IN ('Technical', 'Sports', 'Cultural', 'Social', 'Academic', 'Other')),
    leader_id         INTEGER NULL,
    is_active         INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    max_members       INTEGER NOT NULL DEFAULT 50 CHECK (max_members > 0),
    created_at        TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT fk_club_leader
        FOREIGN KEY (leader_id) REFERENCES auth_user (id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 4. clubs_membership
-- Many-to-Many associative table between auth_user (student) and clubs_club.
-- Tracks join request workflow (pending -> approved/rejected) and role.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS clubs_membership (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    club_id    INTEGER NOT NULL,
    status     TEXT    NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    role       TEXT    NOT NULL DEFAULT 'member' CHECK (role IN ('member', 'leader')),
    joined_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT uq_membership_student_club
        UNIQUE (student_id, club_id),
    CONSTRAINT fk_membership_student
        FOREIGN KEY (student_id) REFERENCES auth_user (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_membership_club
        FOREIGN KEY (club_id) REFERENCES clubs_club (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 5. events_event
-- Club events (public campus-wide or private to approved club members).
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS events_event (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT    NOT NULL CHECK (length(trim(title)) > 0 AND length(title) <= 200),
    slug             TEXT    NOT NULL UNIQUE CHECK (length(trim(slug)) > 0 AND length(slug) <= 50),
    club_id          INTEGER NOT NULL,
    description      TEXT    NOT NULL,
    event_date       TEXT    NOT NULL,
    location         TEXT    NOT NULL CHECK (length(trim(location)) > 0 AND length(location) <= 200),
    poster           TEXT    NULL DEFAULT '' CHECK (poster IS NULL OR length(poster) <= 100),
    max_participants INTEGER NOT NULL DEFAULT 100 CHECK (max_participants > 0),
    is_open          INTEGER NOT NULL DEFAULT 1 CHECK (is_open IN (0, 1)),
    is_public        INTEGER NOT NULL DEFAULT 0 CHECK (is_public IN (0, 1)),
    created_by_id    INTEGER NULL,
    created_at       TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT fk_event_club
        FOREIGN KEY (club_id) REFERENCES clubs_club (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_event_created_by
        FOREIGN KEY (created_by_id) REFERENCES auth_user (id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 6. events_eventregistration
-- Many-to-Many associative table between auth_user (student) and events_event.
-- Tracks registration timestamp and post-event attendance status.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS events_eventregistration (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    event_id      INTEGER NOT NULL,
    registered_at TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    attended      INTEGER NOT NULL DEFAULT 0 CHECK (attended IN (0, 1)),
    CONSTRAINT uq_eventregistration_student_event
        UNIQUE (student_id, event_id),
    CONSTRAINT fk_eventreg_student
        FOREIGN KEY (student_id) REFERENCES auth_user (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_eventreg_event
        FOREIGN KEY (event_id) REFERENCES events_event (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 7. notifications_notification
-- In-app notifications delivered to individual users (polled every 30s).
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications_notification (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient_id      INTEGER NOT NULL,
    title             TEXT    NOT NULL CHECK (length(trim(title)) > 0 AND length(title) <= 200),
    message           TEXT    NOT NULL CHECK (length(trim(message)) > 0),
    notification_type TEXT    NOT NULL DEFAULT 'system'
                              CHECK (notification_type IN ('event', 'announcement', 'approval', 'system')),
    is_read           INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1)),
    created_at        TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT fk_notification_recipient
        FOREIGN KEY (recipient_id) REFERENCES auth_user (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ----------------------------------------------------------------------------
-- 8. notifications_announcement
-- Club announcements (club_id NOT NULL) or global announcements (club_id NULL).
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications_announcement (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    club_id      INTEGER NULL,
    title        TEXT    NOT NULL CHECK (length(trim(title)) > 0 AND length(title) <= 200),
    content      TEXT    NOT NULL CHECK (length(trim(content)) > 0),
    posted_by_id INTEGER NULL,
    is_pinned    INTEGER NOT NULL DEFAULT 0 CHECK (is_pinned IN (0, 1)),
    created_at   TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%d %H:%M:%f', 'now')),
    CONSTRAINT fk_announcement_club
        FOREIGN KEY (club_id) REFERENCES clubs_club (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT fk_announcement_posted_by
        FOREIGN KEY (posted_by_id) REFERENCES auth_user (id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

-- ============================================================================
-- PERFORMANCE INDEXES
-- Designed directly from application query patterns in views & API viewsets.
-- ============================================================================

-- auth_user: case-insensitive email uniqueness (allauth email login) & active staff queries
CREATE UNIQUE INDEX IF NOT EXISTS idx_auth_user_email_unique
    ON auth_user (lower(email))
    WHERE email <> '';

CREATE INDEX IF NOT EXISTS idx_auth_user_active_staff
    ON auth_user (is_active, is_staff);

-- users_userprofile: admin user search/filter & leader queries
CREATE INDEX IF NOT EXISTS idx_userprofile_dept_year
    ON users_userprofile (department, year_of_study);

CREATE INDEX IF NOT EXISTS idx_userprofile_leader
    ON users_userprofile (is_club_leader);

-- clubs_club: leader lookup & directory listing (active + category + newest)
CREATE INDEX IF NOT EXISTS idx_club_leader
    ON clubs_club (leader_id);

CREATE INDEX IF NOT EXISTS idx_club_active_category_created
    ON clubs_club (is_active, category, created_at DESC);

-- clubs_membership: club roster/pending count, student dashboard, admin pending count
CREATE INDEX IF NOT EXISTS idx_membership_club_status_joined
    ON clubs_membership (club_id, status, joined_at DESC);

CREATE INDEX IF NOT EXISTS idx_membership_student_status
    ON clubs_membership (student_id, status);

CREATE INDEX IF NOT EXISTS idx_membership_status
    ON clubs_membership (status);

-- events_event: club events, public/open event directory, creator FK
CREATE INDEX IF NOT EXISTS idx_event_club_date
    ON events_event (club_id, event_date);

CREATE INDEX IF NOT EXISTS idx_event_public_open_date
    ON events_event (is_public, is_open, event_date);

CREATE INDEX IF NOT EXISTS idx_event_created_by
    ON events_event (created_by_id);

-- events_eventregistration: capacity checks, attendance sheets, student history
CREATE INDEX IF NOT EXISTS idx_eventreg_event_attended
    ON events_eventregistration (event_id, attended);

CREATE INDEX IF NOT EXISTS idx_eventreg_student_attended
    ON events_eventregistration (student_id, attended);

-- notifications_notification: 30-second unread badge polling & filtered inbox
CREATE INDEX IF NOT EXISTS idx_notif_recipient_read_created
    ON notifications_notification (recipient_id, is_read, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_notif_recipient_type_created
    ON notifications_notification (recipient_id, notification_type, created_at DESC);

-- notifications_announcement: pinned-first ordering per club / global
CREATE INDEX IF NOT EXISTS idx_announcement_club_pinned_created
    ON notifications_announcement (club_id, is_pinned DESC, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_announcement_posted_by
    ON notifications_announcement (posted_by_id);

-- ============================================================================
-- DATA INTEGRITY TRIGGERS
-- Prevent capacity overruns at the database engine level.
-- ============================================================================

-- Prevent approving a membership if the club has reached max_members
CREATE TRIGGER IF NOT EXISTS trg_membership_capacity_insert
BEFORE INSERT ON clubs_membership
WHEN NEW.status = 'approved'
BEGIN
    SELECT RAISE(ABORT, 'Club has reached maximum member capacity')
    WHERE (
        SELECT COUNT(*)
        FROM clubs_membership
        WHERE club_id = NEW.club_id AND status = 'approved'
    ) >= (
        SELECT max_members
        FROM clubs_club
        WHERE id = NEW.club_id
    );
END;

CREATE TRIGGER IF NOT EXISTS trg_membership_capacity_update
BEFORE UPDATE OF status ON clubs_membership
WHEN NEW.status = 'approved' AND OLD.status <> 'approved'
BEGIN
    SELECT RAISE(ABORT, 'Club has reached maximum member capacity')
    WHERE (
        SELECT COUNT(*)
        FROM clubs_membership
        WHERE club_id = NEW.club_id AND status = 'approved'
    ) >= (
        SELECT max_members
        FROM clubs_club
        WHERE id = NEW.club_id
    );
END;

-- Prevent registering for an event if it is closed or has reached max_participants
CREATE TRIGGER IF NOT EXISTS trg_eventreg_capacity_and_open
BEFORE INSERT ON events_eventregistration
BEGIN
    SELECT RAISE(ABORT, 'Event registration is closed')
    WHERE (SELECT is_open FROM events_event WHERE id = NEW.event_id) = 0;

    SELECT RAISE(ABORT, 'Event has reached maximum participant capacity')
    WHERE (
        SELECT COUNT(*)
        FROM events_eventregistration
        WHERE event_id = NEW.event_id
    ) >= (
        SELECT max_participants
        FROM events_event
        WHERE id = NEW.event_id
    );
END;

COMMIT;
