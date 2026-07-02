"""
Extra V2 Tests — Case Normalization & Insensitivity
===================================================

Tests that v2 endpoints gracefully handle uppercase, lowercase, and trailing
whitespace in course codes for URL paths, body payloads, and query parameters.
"""

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


def make_course(admin, code: str) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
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


class TestV2CaseNormalization(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO101")
        self.ai = make_course(self.admin, "AI101")
        self.curriculum, self.level = setup_curriculum(self.dept)

    def test_v2_course_lookup_is_case_insensitive(self):
        response = self.client.get(
            f"/api/v1/courses/ALGO101/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["course_code"], "algo101")

        response = self.client.get(
            f"/api/v1/courses/algo101/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["course_code"], "algo101")

    def test_v2_course_create_normalizes_casing(self):
        response = self.client.post(
            "/api/v1/courses/",
            {
                "course_code": "  DS202  ",
                "course_name": "Data Structures V2",
                "credit_hours": 4,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["course_code"], "ds202")

        response_dup = self.client.post(
            "/api/v1/courses/",
            {
                "course_code": "DS202",
                "course_name": "Data Structures Duplicate",
                "credit_hours": 4,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_dup.status_code, status.HTTP_400_BAD_REQUEST)

    def test_v2_prerequisite_actions_normalize_payload(self):
        response = self.client.post(
            f"/api/v1/courses/AI101/add-prerequisite/",
            {"prerequisite": "ALGO101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("algo101", response.data["prerequisites"])

        response_self = self.client.post(
            f"/api/v1/courses/AI101/add-prerequisite/",
            {"prerequisite": "ai101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_self.status_code, status.HTTP_400_BAD_REQUEST)

        response_del = self.client.delete(
            f"/api/v1/courses/AI101/remove-prerequisite/",
            {"prerequisite": "ALGO101"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response_del.status_code, status.HTTP_200_OK)
        self.assertEqual(response_del.data["prerequisites"], [])

    def test_v2_enrollment_requires_completed_prerequisites(self):
        student = make_student("202790001")
        student.student_profile.curriculum = self.curriculum
        student.student_profile.save()
        
        slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")
        
        Enrollment.objects.create(
            course_slot=slot_algo, student=student.student_profile,
            grade=90, status="completed", academic_year="2025/2026"
        )

        response = self.client.post(
            "/api/v1/courses/enrollments/",
            {"course_slot": slot_ai.pk, "student": student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["course_slot"], slot_ai.pk)


class TestEnrollmentSignalsGpa(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202795001")
        self.algo = make_course(self.admin, "ALGO_SIG")
        self.ai = make_course(self.admin, "AI_SIG")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_gpa_updates_on_status_change_and_deletion(self):
        profile = self.student.student_profile
        self.assertEqual(profile.gpa, 0.00)

        enroll_algo = Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=profile,
            grade=95,
            status="completed",
            academic_year="2025/2026"
        )
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 4.00)

        enroll_ai = Enrollment.objects.create(
            course_slot=self.slot_ai,
            student=profile,
            grade=80,
            status="completed",
            academic_year="2025/2026"
        )
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 3.50)

        enroll_ai.status = "dropped"
        enroll_ai.save()
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 4.00)

        enroll_algo.delete()
        profile.refresh_from_db()
        self.assertEqual(profile.gpa, 0.00)
