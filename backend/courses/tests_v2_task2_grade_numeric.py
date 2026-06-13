"""
Task 2 — Migrate Enrollment.grade from Letter to Numeric
==========================================================

Tests for the `Enrollment.grade` field change from `CharField(5)` to
`PositiveSmallIntegerField(null=True, blank=True)` with validators
`[MinValueValidator(0), MaxValueValidator(100)]`.

All tests here must FAIL (or be skipped by Django due to wrong field type)
until the implementation (field change + migration) is in place.

Plan reference: plan.md § Task 2
Test plan reference: plan_test.md § Task 2 — Numeric Grade Migration
Compatibility rules: Compatibility Resolution Rules.md § Rule 6 (Grade Migration)
"""

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from accounts.tests import make_admin, make_department, make_faculty, make_student
from courses.models import Course, Enrollment


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def make_course(admin, dept, code="CS_TASK2_01") -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name="Task 2 Test Course",
        description="",
        credit_hours=3,
        department=dept,
        semester=1,
    )


def make_enrollment(course, student, grade=None, status="active") -> Enrollment:
    return Enrollment.objects.create(
        course=course,
        student=student.student_profile,
        grade=grade,
        status=status,
    )


# ---------------------------------------------------------------------------
# Model field type tests
# ---------------------------------------------------------------------------


class TestEnrollmentGradeFieldType(TestCase):
    """Verify the grade field is PositiveSmallIntegerField, not CharField."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702001")
        self.course = make_course(self.admin, self.dept, "CS_TASK2_FT")

    def test_grade_field_is_integer_type(self):
        """After migration, the DB field must be an integer field, not a char field."""
        field = Enrollment._meta.get_field("grade")
        # PositiveSmallIntegerField → internal_type = 'SmallIntegerField' (in Django)
        internal_type = field.get_internal_type()
        # Accept any integer variant — the plan specifies PositiveSmallIntegerField
        assert internal_type in (
            "PositiveSmallIntegerField",
            "SmallIntegerField",
            "IntegerField",
        ), f"Expected an integer field type, got {internal_type!r}"

    def test_grade_field_is_nullable(self):
        field = Enrollment._meta.get_field("grade")
        assert field.null is True

    def test_grade_field_is_blank(self):
        field = Enrollment._meta.get_field("grade")
        assert field.blank is True


# ---------------------------------------------------------------------------
# plan_test: test_grade_accepts_integer
# ---------------------------------------------------------------------------


class TestGradeAcceptsInteger(TestCase):
    """plan_test: test_grade_accepts_integer — grade=95 must be accepted."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702002")
        self.course = make_course(self.admin, self.dept, "CS_TASK2_AI")

    def test_grade_accepts_integer_95(self):
        """plan_test: test_grade_accepts_integer"""
        enrollment = make_enrollment(self.course, self.student, grade=95)
        enrollment.refresh_from_db()
        assert enrollment.grade == 95

    def test_grade_accepts_integer_0(self):
        enrollment = make_enrollment(self.course, self.student, grade=0)
        enrollment.refresh_from_db()
        assert enrollment.grade == 0

    def test_grade_accepts_integer_100(self):
        student2 = make_student("202702003")
        enrollment = make_enrollment(self.course, student2, grade=100)
        enrollment.refresh_from_db()
        assert enrollment.grade == 100

    def test_grade_accepts_integer_50(self):
        student3 = make_student("202702004")
        enrollment = make_enrollment(self.course, student3, grade=50)
        enrollment.refresh_from_db()
        assert enrollment.grade == 50


# ---------------------------------------------------------------------------
# plan_test: test_grade_allows_null
# ---------------------------------------------------------------------------


class TestGradeAllowsNull(TestCase):
    """plan_test: test_grade_allows_null — grade=None must succeed."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702005")
        self.course = make_course(self.admin, self.dept, "CS_TASK2_NL")

    def test_grade_allows_null(self):
        """plan_test: test_grade_allows_null"""
        enrollment = make_enrollment(self.course, self.student, grade=None)
        enrollment.refresh_from_db()
        assert enrollment.grade is None

    def test_new_enrollment_grade_defaults_to_null(self):
        """Enrollment created without grade should have grade=None."""
        enrollment = Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
        )
        assert enrollment.grade is None


# ---------------------------------------------------------------------------
# plan_test: test_grade_rejects_negative  (via full_clean validator)
# ---------------------------------------------------------------------------


class TestGradeRejectsOutOfRange(TestCase):
    """plan_test: test_grade_rejects_negative, test_grade_rejects_above_100
    Validators are enforced via full_clean() — the same way DRF calls them."""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702006")
        self.course = make_course(self.admin, self.dept, "CS_TASK2_OR")

    def test_grade_rejects_negative(self):
        """plan_test: test_grade_rejects_negative — grade=-1 must fail validation."""
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=-1,
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_above_100(self):
        """plan_test: test_grade_rejects_above_100 — grade=101 must fail validation."""
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=101,
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_large_negative(self):
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=-999,
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_200(self):
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=200,
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_exactly_0_passes_full_clean(self):
        """Boundary: 0 is the minimum valid grade."""
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=0,
        )
        # Should NOT raise
        enrollment.full_clean()

    def test_grade_exactly_100_passes_full_clean(self):
        """Boundary: 100 is the maximum valid grade."""
        enrollment = Enrollment(
            course=self.course,
            student=self.student.student_profile,
            grade=100,
        )
        # Should NOT raise
        enrollment.full_clean()


# ---------------------------------------------------------------------------
# v1 API contract tests — grade field exposed via v1 enrollment endpoint
# ---------------------------------------------------------------------------


class TestV1EnrollmentGradeFieldInResponse(TestCase):
    """Verify the v1 EnrollmentSerializer exposes `grade` as an integer (or null),
    not a letter string, after the field migration.

    Per Compatibility Resolution Rules § Rule 6: updating grade fixture from
    letter to integer is explicitly listed as an *acceptable fixture update*
    because the underlying database type changed.
    """

    def setUp(self):
        from rest_framework.test import APIClient
        from accounts.tests import auth_header

        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702007")
        self.course = make_course(self.admin, self.dept, "CS_TASK2_V1")
        self.enrollment = make_enrollment(
            self.course, self.student, grade=85, status="completed"
        )
        self.client = APIClient()
        self._auth = auth_header(self.admin)

    def test_v1_list_enrollments_grade_is_integer(self):
        """After Task 2, grade must be serialized as integer, not string."""
        from django.urls import reverse

        url = reverse("v1:course-list-enrollments", kwargs={"course_code": self.course.course_code})
        response = self.client.get(url, **self._auth)
        assert response.status_code == 200
        data = response.data
        assert len(data) >= 1
        grade_value = data[0]["grade"]
        # Must be int (or None), NOT a letter string like "A+" or "B"
        assert isinstance(grade_value, int) or grade_value is None, (
            f"Expected integer grade in v1 response, got {grade_value!r} ({type(grade_value).__name__})"
        )
        assert grade_value == 85

    def test_v1_enrollment_response_grade_null_when_not_graded(self):
        """Ungraded enrollment must return grade=null in v1 response."""
        from django.urls import reverse

        student2 = make_student("202702008")
        enrollment2 = Enrollment.objects.create(
            course=self.course,
            student=student2.student_profile,
        )
        url = reverse("v1:course-list-enrollments", kwargs={"course_code": self.course.course_code})
        response = self.client.get(url, **self._auth)
        assert response.status_code == 200
        # Find our ungraded enrollment
        for item in response.data:
            if item["student"] == student2.college_id:
                assert item["grade"] is None
                return
        pytest.fail("Ungraded enrollment not found in response")
