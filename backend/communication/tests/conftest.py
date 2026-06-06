"""
Shared fixtures for the communication test suite.

Fixture graph:
    department
    ├── student_user  → student_profile  → student_member (in chat_group)
    ├── faculty_user  → faculty_profile
    ├── admin_user
    └── course        → chat_group (via signal)

Tokens:
    student_token, faculty_token
"""

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from accounts.models import Department, FacultyProfile, StudentProfile, User
from communication.models import ChatGroup, ChatMember, ChatMessage
from courses.models import Course, CourseFaculty, Enrollment


# ---------------------------------------------------------------------------
# Core fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def department(db):
    return Department.objects.create(name="Computer Science", code="CS")


@pytest.fixture
def student_user(db, department):
    user = User.objects.create_user(
        college_id="STU001",
        password="pass",
        role="student",
        department=department,
        first_name="Alice",
        last_name="Smith",
    )
    StudentProfile.objects.create(user=user, join_date_year=2024)
    return user


@pytest.fixture
def faculty_user(db, department):
    user = User.objects.create_user(
        college_id="FAC001",
        password="pass",
        role="faculty",
        department=department,
        first_name="Bob",
        last_name="Jones",
    )
    FacultyProfile.objects.create(user=user)
    return user


@pytest.fixture
def second_student_user(db, department):
    """A second student — useful for multi-client WebSocket broadcast tests."""
    user = User.objects.create_user(
        college_id="STU002",
        password="pass",
        role="student",
        department=department,
        first_name="Carol",
        last_name="White",
    )
    StudentProfile.objects.create(user=user, join_date_year=2024)
    return user


@pytest.fixture
def admin_user(db, department):
    return User.objects.create_user(
        college_id="ADMIN01",
        password="pass",
        role="admin",
        department=department,
        is_staff=True,
    )


@pytest.fixture
def course(db, department, admin_user):
    """
    Creating a Course fires the signal that auto-creates a ChatGroup.
    All test code that needs a ChatGroup should use this fixture or
    fetch ChatGroup.objects.get(course=course).
    """
    return Course.objects.create(
        course_code="CS301",
        course_name="Data Structures",
        description="",
        credit_hours=3,
        department=department,
        semester=3,
        created_by=admin_user,
    )


@pytest.fixture
def chat_group(course):
    """Return the ChatGroup auto-created by the signal when course was saved."""
    return ChatGroup.objects.get(course=course)


@pytest.fixture
def student_member(chat_group, student_user):
    """Add student_user as a member of chat_group."""
    member, _ = ChatMember.objects.get_or_create(group=chat_group, user=student_user)
    return member


@pytest.fixture
def second_student_member(chat_group, second_student_user):
    """Add second_student_user as a member of chat_group."""
    member, _ = ChatMember.objects.get_or_create(group=chat_group, user=second_student_user)
    return member


# ---------------------------------------------------------------------------
# API client fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def student_token(student_user):
    return str(AccessToken.for_user(student_user))


@pytest.fixture
def faculty_token(faculty_user):
    return str(AccessToken.for_user(faculty_user))


@pytest.fixture
def second_student_token(second_student_user):
    return str(AccessToken.for_user(second_student_user))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def ws_url(course_code: str, token: str = "") -> str:
    """Build a WebSocket URL for the chat consumer."""
    qs = f"?token={token}" if token else ""
    return f"/ws/chat/{course_code}/{qs}"
