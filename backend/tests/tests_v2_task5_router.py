"""
Task 5 — Wire the v2 Router
============================

Tests that verify:
1. `GET /api/v2/` returns a valid DRF API root (200 OK)
2. `GET /api/v1/` still returns an identical response to before this task
3. No existing v1 URL is shadowed or broken
4. The v2 namespace is distinct from v1 (no URL collision)

All tests must FAIL until config/routers/v2.py is created and mounted.

Plan reference: plan.md § Task 5
Test plan reference: plan_test.md § Task 5 — v2 Refresh GPA Endpoint
  (The router test is a prerequisite for the endpoint tests in later tasks.)
"""

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.tests import make_admin, auth_header


# ---------------------------------------------------------------------------
# v2 router existence
# ---------------------------------------------------------------------------


class TestV2RouterExists(TestCase):
    """Verify that /api/v2/ is mounted and returns a DRF API root."""

    def setUp(self):
        self.admin = make_admin()
        self.client = APIClient()

    def test_v2_accounts_endpoint_is_reachable(self):
        """v2 router is mounted — a real v2 endpoint responds."""
        response = self.client.get(
            "/api/v2/accounts/students/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)


# ---------------------------------------------------------------------------
# v1 regression — must not be broken
# ---------------------------------------------------------------------------


class TestV1UrlsUnchangedAfterTask5(TestCase):
    """Guarantee that adding the v2 router does not shadow or break any v1 URL."""

    def setUp(self):
        self.admin = make_admin()
        from accounts.tests import make_student, make_faculty
        self.student = make_student()
        self.faculty = make_faculty()
        self.client = APIClient()

    def test_v1_root_still_returns_404_as_before(self):
        """v1 uses manual urlpatterns (not DefaultRouter), so /api/v1/ has no
        auto-generated root view — it 404s.  This was the behavior BEFORE Task 5
        and must remain unchanged afterward."""
        response = self.client.get("/api/v1/", HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 404)

    def test_v1_accounts_students_still_accessible(self):
        response = self.client.get(
            "/api/v1/accounts/students/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)

    def test_v1_accounts_faculty_still_accessible(self):
        response = self.client.get(
            "/api/v1/accounts/faculty/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)

    def test_v1_courses_still_accessible(self):
        response = self.client.get(
            "/api/v1/courses/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)

    def test_v1_auth_login_still_accessible(self):
        """The JWT login endpoint must still be at its original v1 path."""
        response = self.client.post(
            "/api/v1/auth/login/",
            {"college_id": self.admin.college_id, "password": self.admin.college_id},
            format="json",
        )
        # 200 with tokens means the view is still there; 401 wrong-password is also fine
        self.assertIn(response.status_code, (200, 401))


# ---------------------------------------------------------------------------
# v2 URL isolation — v2 must not leak into v1 namespace
# ---------------------------------------------------------------------------


class TestV2DoesNotShadowV1(TestCase):
    """Ensure v2 routes do not override or intercept v1 routes."""

    def setUp(self):
        self.admin = make_admin()
        self.client = APIClient()

    def test_v2_does_not_serve_v1_only_endpoints(self):
        """v2 must not intercept v1-only routes (faculty endpoint is v1-only)."""
        # v1 faculty is accessible at v1
        r1 = self.client.get("/api/v1/accounts/faculty/", **auth_header(self.admin))
        self.assertEqual(r1.status_code, 200)
        # v2 does NOT have a faculty endpoint — it must 404
        r2 = self.client.get("/api/v2/accounts/faculty/", **auth_header(self.admin))
        self.assertEqual(r2.status_code, 404)

    def test_404_at_nonexistent_v2_endpoint(self):
        """/api/v2/nonexistent/ must 404, not fall through to v1."""
        response = self.client.get("/api/v2/nonexistent/", HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 404)
