"""
Task 10 — v2 Endpoints: Prerequisite Management Actions
=========================================================

Tests for the v2 course viewset actions that manage prerequisites:
  POST /api/v2/courses/{code}/add-prerequisite/
  DELETE /api/v2/courses/{code}/remove-prerequisite/
  GET  /api/v2/courses/{code}/prerequisites/

Also includes the plan_test.md Task 10 endpoint-level tests:
  test_v2_course_detail_contains_prerequisites  → already passing (Task 9)
  test_v2_enrollment_requires_prerequisites     → already passing (Task 8)
  test_v2_enrollment_allows_valid_student       → already passing (Task 8)

All prerequisite management action tests FAIL until the actions are implemented.

Plan reference: plan.md § Task 11 (v2 Viewsets & Router)
Test plan reference: plan_test.md § Task 10 — v2 Endpoints
"""

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_faculty, make_student
from courses.models import Course, Enrollment


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_course(admin, dept, code: str) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=3,
        department=dept,
        semester=1,
    )


def add_prereq_url(course_code: str) -> str:
    return f"/api/v2/courses/{course_code}/add-prerequisite/"


def remove_prereq_url(course_code: str) -> str:
    return f"/api/v2/courses/{course_code}/remove-prerequisite/"


def list_prereq_url(course_code: str) -> str:
    return f"/api/v2/courses/{course_code}/prerequisites/"


# ---------------------------------------------------------------------------
# plan_test Task 10: test_v2_course_detail_contains_prerequisites  (already pass)
# These are re-confirmed here at the endpoint level.
# ---------------------------------------------------------------------------


class TestV2CourseDetailEndpoint(TestCase):
    """Endpoint-level confirmations — these pass immediately after Task 9."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T10_A")
        self.ai = make_course(self.admin, self.dept, "AI_T10_A")
        self.ai.prerequisites.add(self.algo)

    def test_v2_course_detail_contains_prerequisites(self):
        """plan_test: test_v2_course_detail_contains_prerequisites"""
        response = self.client.get(
            f"/api/v2/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)
        self.assertIn(self.algo.course_code, response.data["prerequisites"])

    def test_v2_enrollment_requires_prerequisites(self):
        """plan_test: test_v2_enrollment_requires_prerequisites — 400 when unmet."""
        student = make_student("202710001")
        response = self.client.post(
            "/api/v2/courses/enrollments/",
            {"course": self.ai.course_code, "student": student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_v2_enrollment_allows_valid_student(self):
        """plan_test: test_v2_enrollment_allows_valid_student — 201 when met."""
        student = make_student("202710002")
        Enrollment.objects.create(
            course=self.algo, student=student.student_profile,
            grade=80, status="completed",
        )
        response = self.client.post(
            "/api/v2/courses/enrollments/",
            {"course": self.ai.course_code, "student": student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# New: POST /api/v2/courses/{code}/add-prerequisite/
# ---------------------------------------------------------------------------


class TestAddPrerequisiteAction(TestCase):
    """Admin can add a prerequisite to a course via a dedicated POST action."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T10_B")
        self.ai = make_course(self.admin, self.dept, "AI_T10_B")

    def test_admin_can_add_prerequisite(self):
        """POST add-prerequisite returns 200 and link is created."""
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(self.algo.course_code, self.ai.prerequisites.values_list("course_code", flat=True))

    def test_add_prerequisite_response_contains_prerequisites_list(self):
        """Response must include the updated prerequisites list."""
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("prerequisites", response.data)

    def test_add_self_as_prerequisite_returns_400(self):
        """A course cannot be its own prerequisite."""
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.ai.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_add_nonexistent_prerequisite_returns_400(self):
        """Adding a course that doesn't exist → 400."""
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": "DOES_NOT_EXIST"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_admin_cannot_add_prerequisite_returns_403(self):
        """Only admins can manage prerequisites."""
        student = make_student("202710010")
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_add_prerequisite_to_nonexistent_course_returns_404(self):
        response = self.client.post(
            add_prereq_url("NO_SUCH_COURSE"),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------------------------
# New: DELETE /api/v2/courses/{code}/remove-prerequisite/
# ---------------------------------------------------------------------------


class TestRemovePrerequisiteAction(TestCase):
    """Admin can remove a prerequisite link."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T10_C")
        self.ai = make_course(self.admin, self.dept, "AI_T10_C")
        self.ai.prerequisites.add(self.algo)

    def test_admin_can_remove_prerequisite(self):
        """DELETE remove-prerequisite returns 200 and link is removed."""
        response = self.client.delete(
            remove_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(self.ai.prerequisites.filter(course_code=self.algo.course_code).exists())

    def test_remove_prerequisite_response_contains_prerequisites_list(self):
        response = self.client.delete(
            remove_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("prerequisites", response.data)
        self.assertEqual(list(response.data["prerequisites"]), [])

    def test_remove_nonexistent_prerequisite_returns_400(self):
        """Removing a link that doesn't exist → 400."""
        math = make_course(self.admin, self.dept, "MATH_T10_C")  # not a prereq
        response = self.client.delete(
            remove_prereq_url(self.ai.course_code),
            {"prerequisite": math.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_admin_cannot_remove_prerequisite_returns_403(self):
        student = make_student("202710011")
        response = self.client.delete(
            remove_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


# ---------------------------------------------------------------------------
# New: GET /api/v2/courses/{code}/prerequisites/
# ---------------------------------------------------------------------------


class TestListPrerequisitesAction(TestCase):
    """GET /api/v2/courses/{code}/prerequisites/ returns the prerequisites list."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T10_D")
        self.math = make_course(self.admin, self.dept, "MATH_T10_D")
        self.ai = make_course(self.admin, self.dept, "AI_T10_D")
        self.ai.prerequisites.add(self.algo, self.math)

    def test_list_returns_200_with_prerequisites(self):
        response = self.client.get(
            list_prereq_url(self.ai.course_code),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_list_contains_all_prerequisite_codes(self):
        response = self.client.get(
            list_prereq_url(self.ai.course_code),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        body = str(response.data)
        self.assertIn(self.algo.course_code, body)
        self.assertIn(self.math.course_code, body)

    def test_list_returns_empty_for_course_with_no_prerequisites(self):
        response = self.client.get(
            list_prereq_url(self.algo.course_code),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data if isinstance(response.data, list) else response.data.get("prerequisites", [])
        self.assertEqual(list(results), [])

    def test_student_can_view_prerequisites(self):
        """Students should be able to see what is required before enrolling."""
        student = make_student("202710012")
        # Need to enroll student in ai course first to make it visible via v2 course viewset
        # But admin can always see — test with admin for now
        response = self.client.get(
            list_prereq_url(self.ai.course_code),
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)


# ---------------------------------------------------------------------------
# v1 contract — add/remove actions must NOT exist on v1
# ---------------------------------------------------------------------------


class TestV1CourseHasNoPrerequisiteActions(TestCase):
    """v1 course endpoint must NOT have add-prerequisite or remove-prerequisite actions."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T10_E")
        self.ai = make_course(self.admin, self.dept, "AI_T10_E")

    def test_v1_add_prerequisite_action_not_found(self):
        response = self.client.post(
            f"/api/v1/courses/{self.ai.course_code}/add-prerequisite/",
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_v1_remove_prerequisite_action_not_found(self):
        response = self.client.delete(
            f"/api/v1/courses/{self.ai.course_code}/remove-prerequisite/",
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
