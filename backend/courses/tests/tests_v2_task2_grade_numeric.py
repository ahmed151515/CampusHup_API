"""
Task 2 — Migrate Enrollment.grade from Letter to Numeric
==========================================================
"""

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from accounts.tests import make_admin, make_department, make_faculty, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def make_course(admin, code="CS_TASK2_01") -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name="Task 2 Test Course",
        description="",
        credit_hours=3,
    )

def setup_curriculum(dept):
    curriculum = Curriculum.objects.create(
        department=dept, name="Test Curriculum", catalog_year=2025,
        graduation_min_credits=120, max_credits_per_semester=18, max_credits_per_summer=6
    )
    level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
    return curriculum, level

def make_enrollment(slot, student, grade=None, status="active") -> Enrollment:
    return Enrollment.objects.create(
        course_slot=slot,
        student=student.student_profile,
        grade=grade,
        status=status,
        academic_year="2025/2026"
    )


# ---------------------------------------------------------------------------
# Model field type tests
# ---------------------------------------------------------------------------


class TestEnrollmentGradeFieldType(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702001")
        self.course = make_course(self.admin, "CS_TASK2_FT")

    def test_grade_field_is_integer_type(self):
        field = Enrollment._meta.get_field("grade")
        internal_type = field.get_internal_type()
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
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702002")
        self.course = make_course(self.admin, "CS_TASK2_AI")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_grade_accepts_integer_95(self):
        enrollment = make_enrollment(self.slot, self.student, grade=95)
        enrollment.refresh_from_db()
        assert enrollment.grade == 95

    def test_grade_accepts_integer_0(self):
        enrollment = make_enrollment(self.slot, self.student, grade=0)
        enrollment.refresh_from_db()
        assert enrollment.grade == 0

    def test_grade_accepts_integer_100(self):
        student2 = make_student("202702003")
        enrollment = make_enrollment(self.slot, student2, grade=100)
        enrollment.refresh_from_db()
        assert enrollment.grade == 100

    def test_grade_accepts_integer_50(self):
        student3 = make_student("202702004")
        enrollment = make_enrollment(self.slot, student3, grade=50)
        enrollment.refresh_from_db()
        assert enrollment.grade == 50


# ---------------------------------------------------------------------------
# plan_test: test_grade_allows_null
# ---------------------------------------------------------------------------


class TestGradeAllowsNull(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702005")
        self.course = make_course(self.admin, "CS_TASK2_NL")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_grade_allows_null(self):
        enrollment = make_enrollment(self.slot, self.student, grade=None)
        enrollment.refresh_from_db()
        assert enrollment.grade is None

    def test_new_enrollment_grade_defaults_to_null(self):
        enrollment = Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            academic_year="2025/2026"
        )
        assert enrollment.grade is None


# ---------------------------------------------------------------------------
# plan_test: test_grade_rejects_negative  (via full_clean validator)
# ---------------------------------------------------------------------------


class TestGradeRejectsOutOfRange(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202702006")
        self.course = make_course(self.admin, "CS_TASK2_OR")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_grade_rejects_negative(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=-1,
            academic_year="2025/2026"
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_above_100(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=101,
            academic_year="2025/2026"
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_large_negative(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=-999,
            academic_year="2025/2026"
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_rejects_200(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=200,
            academic_year="2025/2026"
        )
        with pytest.raises(ValidationError):
            enrollment.full_clean()

    def test_grade_exactly_0_passes_full_clean(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=0,
            academic_year="2025/2026"
        )
        enrollment.full_clean()

    def test_grade_exactly_100_passes_full_clean(self):
        enrollment = Enrollment(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=100,
            academic_year="2025/2026"
        )
        enrollment.full_clean()


# ---------------------------------------------------------------------------
# v1 API contract tests
# ---------------------------------------------------------------------------


# Retired as part of v1/v2 consolidation — kept for rollback reference
# class TestV1EnrollmentGradeFieldInResponse(TestCase):
#     def setUp(self):
#         from rest_framework.test import APIClient
#         from accounts.tests import auth_header
# 
#         self.dept = make_department()
#         self.admin = make_admin()
#         self.student = make_student("202702007")
#         self.course = make_course(self.admin, "CS_TASK2_V1")
#         self.curriculum, self.level = setup_curriculum(self.dept)
#         self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")
#         
#         self.enrollment = make_enrollment(
#             self.slot, self.student, grade=85, status="completed"
#         )
#         self.client = APIClient()
#         self._auth = auth_header(self.admin)
# 
#     def test_v1_list_enrollments_grade_is_letter(self):
#         from django.urls import reverse
#         url = reverse("v1:course-list-enrollments", kwargs={"course_code": self.course.course_code})
#         response = self.client.get(url, **self._auth)
#         assert response.status_code == 200
#         data = response.data
#         assert len(data) >= 1
#         grade_value = data[0]["grade"]
#         assert isinstance(grade_value, str) or grade_value is None, (
#             f"Expected letter grade in v1 response, got {grade_value!r} ({type(grade_value).__name__})"
#         )
#         assert grade_value == "B+"
# 
#     def test_v1_enrollment_response_grade_null_when_not_graded(self):
#         from django.urls import reverse
#         student2 = make_student("202702008")
#         enrollment2 = Enrollment.objects.create(
#             course_slot=self.slot,
#             student=student2.student_profile,
#             academic_year="2025/2026"
#         )
#         url = reverse("v1:course-list-enrollments", kwargs={"course_code": self.course.course_code})
#         response = self.client.get(url, **self._auth)
#         assert response.status_code == 200
#         for item in response.data:
#             if item["student"] == student2.college_id:
#                 assert item["grade"] is None
#                 return
#         pytest.fail("Ungraded enrollment not found in response")
