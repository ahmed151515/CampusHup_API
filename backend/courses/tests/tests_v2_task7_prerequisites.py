"""
Task 7 — Course.prerequisites ManyToManyField
==============================================

Tests for the `Course.prerequisites` self-referential M2M field.

All tests must FAIL until the field and migration are in place.

Plan reference: plan.md § Task 7
Test plan reference: plan_test.md § Task 7 — Prerequisite Model Field
  (test_prerequisite_model_field, test_add_remove_prerequisite,
   test_self_prerequisite_rejected, test_v1_course_response_shape_unchanged)
"""

import pytest
from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.tests import make_admin, make_department
from courses.models import Course


# ---------------------------------------------------------------------------
# Shared helpers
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


# ---------------------------------------------------------------------------
# plan_test: test_prerequisite_model_field
# ---------------------------------------------------------------------------


class TestPrerequisiteModelField(TestCase):
    """plan_test: test_prerequisite_model_field
    Course must have a `prerequisites` ManyToManyField that is self-referential
    (to 'self'), symmetrical=False, and blank=True.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()

    def test_prerequisites_field_exists(self):
        """plan_test: test_prerequisite_model_field"""
        assert hasattr(Course, "prerequisites"), (
            "Course must have a 'prerequisites' field"
        )

    def test_prerequisites_is_many_to_many(self):
        field = Course._meta.get_field("prerequisites")
        from django.db.models.fields.related import ManyToManyField
        assert isinstance(field, ManyToManyField), (
            f"Expected ManyToManyField, got {type(field).__name__}"
        )

    def test_prerequisites_is_self_referential(self):
        """The M2M must point to the same Course model."""
        field = Course._meta.get_field("prerequisites")
        assert field.related_model is Course or field.related_model == "self"

    def test_prerequisites_is_not_symmetrical(self):
        """A→B as prerequisite does NOT imply B→A."""
        field = Course._meta.get_field("prerequisites")
        assert not field.remote_field.symmetrical, (
            "prerequisites must be non-symmetrical"
        )

    def test_prerequisites_is_blank(self):
        """Field must be blank=True — a course need not have prerequisites."""
        field = Course._meta.get_field("prerequisites")
        assert field.blank is True


# ---------------------------------------------------------------------------
# plan_test: test_add_remove_prerequisite
# ---------------------------------------------------------------------------


class TestAddRemovePrerequisite(TestCase):
    """plan_test: test_add_remove_prerequisite"""

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.course_a = make_course(self.admin, self.dept, "CS_T7_A")
        self.course_b = make_course(self.admin, self.dept, "CS_T7_B")
        self.course_c = make_course(self.admin, self.dept, "CS_T7_C")

    def test_add_single_prerequisite(self):
        """plan_test: test_add_remove_prerequisite — add"""
        self.course_b.prerequisites.add(self.course_a)
        assert self.course_a in self.course_b.prerequisites.all()

    def test_remove_prerequisite(self):
        """plan_test: test_add_remove_prerequisite — remove"""
        self.course_b.prerequisites.add(self.course_a)
        self.course_b.prerequisites.remove(self.course_a)
        assert self.course_a not in self.course_b.prerequisites.all()

    def test_add_multiple_prerequisites(self):
        self.course_c.prerequisites.add(self.course_a)
        self.course_c.prerequisites.add(self.course_b)
        prereqs = list(self.course_c.prerequisites.all())
        assert self.course_a in prereqs
        assert self.course_b in prereqs
        assert len(prereqs) == 2

    def test_prerequisites_not_symmetrical(self):
        """A is a prerequisite of B, but B is NOT a prerequisite of A."""
        self.course_b.prerequisites.add(self.course_a)
        assert self.course_a in self.course_b.prerequisites.all()
        # Non-symmetrical: reverse must be empty
        assert self.course_b not in self.course_a.prerequisites.all()

    def test_course_with_no_prerequisites_is_valid(self):
        """A fresh course must have zero prerequisites."""
        course = make_course(self.admin, self.dept, "CS_T7_D")
        assert course.prerequisites.count() == 0

    def test_clear_prerequisites(self):
        self.course_c.prerequisites.set([self.course_a, self.course_b])
        assert self.course_c.prerequisites.count() == 2
        self.course_c.prerequisites.clear()
        assert self.course_c.prerequisites.count() == 0

    def test_set_prerequisites(self):
        self.course_c.prerequisites.set([self.course_a, self.course_b])
        assert self.course_c.prerequisites.count() == 2

    def test_reverse_accessor_works(self):
        """course_a.required_by should list courses that need course_a."""
        self.course_b.prerequisites.add(self.course_a)
        # The reverse accessor name is set in the plan as 'required_by'
        assert hasattr(self.course_a, "required_by"), (
            "Course must expose a 'required_by' reverse accessor"
        )
        assert self.course_b in self.course_a.required_by.all()


# ---------------------------------------------------------------------------
# plan_test: test_self_prerequisite_rejected
# ---------------------------------------------------------------------------


class TestSelfPrerequisiteRejected(TestCase):
    """plan_test: test_self_prerequisite_rejected
    A course cannot be its own prerequisite.
    This is enforced by a custom validator/clean, not at the DB level.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.course = make_course(self.admin, self.dept, "CS_T7_SELF")

    def test_self_prerequisite_raises_validation_error(self):
        """plan_test: test_self_prerequisite_rejected
        Course.clean() must raise ValidationError when a course lists itself.
        """
        self.course.prerequisites.add(self.course)  # M2M allows it at DB level
        with pytest.raises(ValidationError):
            self.course.clean()

    def test_clean_passes_for_normal_prerequisite(self):
        """clean() must NOT raise for a valid (non-self) prerequisite."""
        dept = make_department()
        admin = make_admin("ADMIN02")
        other = make_course(admin, dept, "CS_T7_OTHER")
        self.course.prerequisites.add(other)
        # Should not raise
        self.course.clean()


# ---------------------------------------------------------------------------
# plan_test: test_v1_course_response_shape_unchanged
# ---------------------------------------------------------------------------


class TestV1CourseResponseShapeUnchanged(TestCase):
    """plan_test: test_v1_course_response_shape_unchanged
    The v1 course list/detail endpoints must not expose `prerequisites`.
    The v1 serializer must remain identical.
    """

    def setUp(self):
        from rest_framework.test import APIClient
        from accounts.tests import auth_header

        self.dept = make_department()
        self.admin = make_admin()
        self.course = make_course(self.admin, self.dept, "CS_T7_V1")
        self.client = APIClient()
        self._auth = auth_header(self.admin)

    def test_v1_course_list_does_not_include_prerequisites_field(self):
        """plan_test: test_v1_course_response_shape_unchanged"""
        response = self.client.get("/api/v1/courses/", **self._auth)
        assert response.status_code == 200
        results = response.data
        if isinstance(results, dict):
            results = results.get("results", [])
        assert len(results) >= 1
        assert "prerequisites" not in results[0], (
            "v1 course response must NOT expose 'prerequisites' field"
        )

    def test_v1_course_detail_does_not_include_prerequisites_field(self):
        response = self.client.get(
            f"/api/v1/courses/{self.course.course_code}/", **self._auth
        )
        assert response.status_code == 200
        assert "prerequisites" not in response.data, (
            "v1 course detail must NOT expose 'prerequisites' field"
        )

    def test_v1_course_create_still_works(self):
        """Creating a course via v1 must still work without prerequisites."""
        from accounts.models import Department
        dept = Department.objects.first()
        response = self.client.post(
            "/api/v1/courses/",
            {
                "course_code": "CS_T7_NEW",
                "course_name": "New Course",
                "description": "",
                "credit_hours": 3,
                "department": dept.code,
                "semester": 1,
            },
            format="json",
            **self._auth,
        )
        assert response.status_code == 201
        assert "prerequisites" not in response.data
