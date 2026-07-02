"""
Task 8 — Enrollment Prerequisite Validation (v2 only)
======================================================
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
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_course(admin, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
    )

def setup_curriculum(dept):
    curriculum = Curriculum.objects.create(
        department=dept, name="Test Curriculum", catalog_year=2025,
        graduation_min_credits=120, max_credits_per_semester=18, max_credits_per_summer=6
    )
    level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
    return curriculum, level


def v2_enroll_url():
    return "/api/v1/courses/enrollments/"


def v1_enroll_course_url(course_code: str) -> str:
    return f"/api/v1/courses/{course_code}/enroll/"


# ---------------------------------------------------------------------------
# Admin enrolls student
# ---------------------------------------------------------------------------


class TestV2EnrollmentWithoutPrerequisites(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708001")
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO101")
        self.ai = make_course(self.admin, "AI201")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_enrollment_blocked_when_prerequisite_not_completed(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_enrollment_blocked_when_prerequisite_only_active(self):
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_enrollment_blocked_when_prerequisite_dropped(self):
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=None,
            status="dropped",
            academic_year="2025/2026"
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class TestErrorContainsMissingCourseCodes(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708002")
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO102")
        self.ai = make_course(self.admin, "AI202")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_error_response_contains_missing_prerequisite_code(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        body = response.data
        self.assertIn("course_slot", body)
        error_text = " ".join(str(e) for e in body["course_slot"]).lower()
        self.assertIn(self.algo.course_code.lower(), error_text)

    def test_error_response_mentions_missing_prerequisite_keyword(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        error_text = " ".join(str(e) for e in response.data.get("course_slot", [])).lower()
        self.assertIn("prerequisite", error_text)

    def test_error_lists_all_missing_prerequisites(self):
        math = make_course(self.admin, "MATH102")
        self.ai.prerequisites.add(math)
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        error_text = str(response.data).lower()
        self.assertIn(self.algo.course_code.lower(), error_text)
        self.assertIn(math.course_code.lower(), error_text)


class TestV2EnrollmentWithCompletedPrerequisites(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708003")
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO103")
        self.ai = make_course(self.admin, "AI203")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")
        
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=85,
            status="completed",
            academic_year="2025/2026"
        )

    def test_enrollment_allowed_when_prerequisites_completed(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_enrollment_allowed_with_multiple_prerequisites_all_completed(self):
        math = make_course(self.admin, "MATH103")
        self.ai.prerequisites.add(math)
        slot_math = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=math, semester="1")
        Enrollment.objects.create(
            course_slot=slot_math,
            student=self.student.student_profile,
            grade=90,
            status="completed",
            academic_year="2025/2026"
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "student": self.student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_enrollment_allowed_when_no_prerequisites(self):
        free_course = make_course(self.admin, "FREE103")
        slot_free = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=free_course, semester="1")
        response = self.client.post(
            v2_enroll_url(),
            {
                "course_slot": slot_free.pk,
                "student": self.student.student_profile.pk,
                "academic_year": "2025/2026"
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


class TestStudentSelfEnrollment(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202708010")
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO201")
        self.ai = make_course(self.admin, "AI301")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_student_self_enroll_no_prereqs_returns_201(self):
        free = make_course(self.admin, "FREE201")
        slot_free = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=free, semester="1")
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": slot_free.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_self_enroll_missing_prereq_returns_400(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_student_self_enroll_with_completed_prereq_returns_201(self):
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=80,
            status="completed",
            academic_year="2025/2026"
        )
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_ai.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_student_cannot_enroll_another_student(self):
        other = make_student("202708011")
        free = make_course(self.admin, "FREE202")
        slot_free = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=free, semester="1")
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": slot_free.pk, "student": other.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Enrollment.objects.filter(
                student=self.student.student_profile, course_slot=slot_free
            ).exists()
        )
        self.assertFalse(
            Enrollment.objects.filter(
                student=other.student_profile, course_slot=slot_free
            ).exists(),
        )

    def test_faculty_cannot_enroll_returns_403(self):
        faculty = make_faculty("DR701")
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_algo.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(faculty),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_returns_401(self):
        response = self.client.post(
            v2_enroll_url(),
            {"course_slot": self.slot_algo.pk, "academic_year": "2025/2026"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_student_sees_only_own_enrollments_in_list(self):
        other = make_student("202708012")
        free = make_course(self.admin, "FREE203")
        slot_free = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=free, semester="1")
        
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        Enrollment.objects.create(
            course_slot=slot_free,
            student=other.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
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
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        response = self.client.patch(
            f"/api/v1/courses/enrollments/{enrollment.pk}/",
            {"status": "completed", "grade": 95},
            format="json",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_student_cannot_delete_own_enrollment(self):
        enrollment = Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        response = self.client.delete(
            f"/api/v1/courses/enrollments/{enrollment.pk}/",
            **auth_header(self.student),
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


# Retired as part of v1/v2 consolidation — kept for rollback reference
# class TestV1EnrollmentUnaffectedByTask8(TestCase):
#     def setUp(self):
#         self.dept = make_department()
#         self.admin = make_admin()
#         self.student = make_student("202708004")
#         self.client = APIClient()
#         self.algo = make_course(self.admin, "ALGO104")
#         self.ai = make_course(self.admin, "AI204")
#         self.ai.prerequisites.add(self.algo)
# 
#     def test_v1_enrollment_ignores_prerequisites(self):
#         response = self.client.post(
#             v1_enroll_course_url(self.ai.course_code),
#             {"student": self.student.student_profile.pk},
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertIn(
#             response.status_code,
#             (status.HTTP_200_OK, status.HTTP_201_CREATED),
#         )
# 
#     def test_v1_enrollment_endpoint_still_accessible(self):
#         response = self.client.post(
#             v1_enroll_course_url(self.ai.course_code),
#             {},
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertNotEqual(response.status_code, status.HTTP_404_NOT_FOUND)
