"""
Task 8 — Enrollment Prerequisite Validation (v2 only)
======================================================

Rules under test:
  - Student  → self-enrolls (sends only course, student auto-filled from token)
  - Admin    → enrolls any student (must send student PK + course)
  - Faculty  → 403
  - Unauth   → 401

The v1 enrollment endpoint must remain completely unaffected.

Plan reference: plan.md § Task 8
Test plan reference: plan_test.md § Task 8
"""

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import (
    auth_header,
    make_admin,
    make_department,
    make_faculty,
    make_student,
)
from courses.models import Course, Enrollment


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_course(admin, dept, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
        department=dept,
        semester=1,
    )


def v2_enroll_url():
    return "/api/v2/courses/enrollments/"


def v1_enroll_course_url(course_code: str) -> str:
    return f"/api/v1/courses/{course_code}/enroll/"


# ---------------------------------------------------------------------------
# Admin enrolls student — plan_test: test_v2_enrollment_without_prerequisites
# ---------------------------------------------------------------------------


class TestV2EnrollmentWithoutPrerequisites(TestCase):
    """Admin tries to enroll student who hasn't completed prerequisites → 400."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708001")
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO101")
        self.ai = make_course(self.admin, self.dept, "AI201")
        self.ai.prerequisites.add(self.algo)

    def test_enrollment_blocked_when_prerequisite_not_completed(self):
        """plan_test: test_v2_enrollment_without_prerequisites"""
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_enrollment_blocked_when_prerequisite_only_active(self):
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_enrollment_blocked_when_prerequisite_dropped(self):
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=None,
            status="dropped",
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# plan_test: test_error_contains_missing_course_codes
# ---------------------------------------------------------------------------


class TestErrorContainsMissingCourseCodes(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708002")
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO102")
        self.ai = make_course(self.admin, self.dept, "AI202")
        self.ai.prerequisites.add(self.algo)

    def test_error_response_contains_missing_prerequisite_code(self):
        """plan_test: test_error_contains_missing_course_codes"""
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        body = response.data
        self.assertIn("course", body)
        error_text = " ".join(str(e) for e in body["course"]).lower()
        self.assertIn(self.algo.course_code.lower(), error_text)

    def test_error_response_mentions_missing_prerequisite_keyword(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        error_text = " ".join(str(e) for e in response.data.get("course", [])).lower()
        self.assertIn("prerequisite", error_text)

    def test_error_lists_all_missing_prerequisites(self):
        math = make_course(self.admin, self.dept, "MATH102")
        self.ai.prerequisites.add(math)
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        error_text = str(response.data).lower()
        self.assertIn(self.algo.course_code.lower(), error_text)
        self.assertIn(math.course_code.lower(), error_text)


# ---------------------------------------------------------------------------
# plan_test: test_v2_enrollment_with_completed_prerequisites → 201  (admin)
# ---------------------------------------------------------------------------


class TestV2EnrollmentWithCompletedPrerequisites(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708003")
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO103")
        self.ai = make_course(self.admin, self.dept, "AI203")
        self.ai.prerequisites.add(self.algo)
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=85,
            status="completed",
        )

    def test_enrollment_allowed_when_prerequisites_completed(self):
        """plan_test: test_v2_enrollment_with_completed_prerequisites"""
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_enrollment_allowed_with_multiple_prerequisites_all_completed(self):
        math = make_course(self.admin, self.dept, "MATH103")
        self.ai.prerequisites.add(math)
        Enrollment.objects.create(
            course=math,
            student=self.student.student_profile,
            grade=90,
            status="completed",
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code, "student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_enrollment_allowed_when_no_prerequisites(self):
        free_course = make_course(self.admin, self.dept, "FREE103")
        response = self.client.post(
            v2_enroll_url(),
            {
                "course": free_course.course_code,
                "student": self.student.student_profile.pk,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# Student self-enrollment (new behavior)
# ---------------------------------------------------------------------------


class TestStudentSelfEnrollment(TestCase):
    """Students POST /api/v2/courses/enrollments/ with just {"course": "..."}.
    The student field is auto-filled from request.user.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708010")
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO201")
        self.ai = make_course(self.admin, self.dept, "AI301")
        self.ai.prerequisites.add(self.algo)

    def test_student_self_enroll_no_prereqs_returns_201(self):
        free = make_course(self.admin, self.dept, "FREE201")
        response = self.client.post(
            v2_enroll_url(),
            {"course": free.course_code},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_self_enroll_missing_prereq_returns_400(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_self_enroll_with_completed_prereq_returns_201(self):
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=80,
            status="completed",
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.ai.course_code},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_cannot_enroll_another_student(self):
        """Even if student supplies another student's PK, it's overridden to self."""
        other = make_student("202708011")
        free = make_course(self.admin, self.dept, "FREE202")
        response = self.client.post(
            v2_enroll_url(),
            {"course": free.course_code, "student": other.student_profile.pk},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student.student_profile, course=free
            ).exists(),
            "Enrollment must be for the calling student, not the supplied PK",
        )
        self.assertFalse(
            Enrollment.objects.filter(
                student=other.student_profile, course=free
            ).exists(),
        )

    def test_faculty_cannot_enroll_returns_403(self):
        faculty = make_faculty("DR701")
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.algo.course_code},
            format="json",
            **auth_header(faculty),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_returns_401(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course": self.algo.course_code},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_student_sees_only_own_enrollments_in_list(self):
        """GET /api/v2/courses/enrollments/ as student returns only their own."""
        other = make_student("202708012")
        free = make_course(self.admin, self.dept, "FREE203")
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
        )
        Enrollment.objects.create(
            course=free,
            student=other.student_profile,
            grade=None,
            status="active",
        )
        response = self.client.get(v2_enroll_url(), **auth_header(self.student))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = (
            response.data
            if isinstance(response.data, list)
            else response.data.get("results", response.data)
        )
        student_ids = {e["student"] for e in results}
        self.assertEqual(student_ids, {self.student.student_profile.pk})

    def test_student_cannot_patch_own_enrollment(self):
        enrollment = Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
        )
        response = self.client.patch(
            f"/api/v2/courses/enrollments/{enrollment.pk}/",
            {"status": "completed", "grade": 95},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_delete_own_enrollment(self):
        enrollment = Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
        )
        response = self.client.delete(
            f"/api/v2/courses/enrollments/{enrollment.pk}/",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


# ---------------------------------------------------------------------------
# v1 enrollment unaffected
# ---------------------------------------------------------------------------


class TestV1EnrollmentUnaffectedByTask8(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708004")
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO104")
        self.ai = make_course(self.admin, self.dept, "AI204")
        self.ai.prerequisites.add(self.algo)

    def test_v1_enrollment_ignores_prerequisites(self):
        """v1 must allow enrollment even without completed prerequisites."""
        response = self.client.post(
            v1_enroll_course_url(self.ai.course_code),
            {"student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertIn(
            response.status_code,
            (status.HTTP_200_OK, status.HTTP_201_CREATED),
            f"v1 must not check prerequisites. Got {response.status_code}: {response.data}",
        )

    def test_v1_enrollment_endpoint_still_accessible(self):
        response = self.client.post(
            v1_enroll_course_url(self.ai.course_code),
            {},
            format="json",
            **auth_header(self.admin),
        )
        self.assertNotEqual(response.status_code, status.HTTP_404_NOT_FOUND)
