"""
Task 10 — v2 Endpoints: Prerequisite Management Actions
=========================================================
"""

from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_faculty, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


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


def add_prereq_url(course_code: str) -> str:
    return f"/api/v1/courses/{course_code}/add-prerequisite/"


def remove_prereq_url(course_code: str) -> str:
    return f"/api/v1/courses/{course_code}/remove-prerequisite/"


def list_prereq_url(course_code: str) -> str:
    return f"/api/v1/courses/{course_code}/prerequisites/"


# ---------------------------------------------------------------------------
# plan_test Task 10: test_v2_course_detail_contains_prerequisites
# ---------------------------------------------------------------------------


class TestV2CourseDetailEndpoint(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO_T10_A")
        self.ai = make_course(self.admin, "AI_T10_A")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_v2_course_detail_contains_prerequisites(self):
        response = self.client.get(
            f"/api/v1/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)
        self.assertIn(self.algo.course_code, response.data["prerequisites"])

    def test_v2_enrollment_requires_prerequisites(self):
        student = make_student("202710001")
        student.student_profile.curriculum = self.curriculum
        student.student_profile.save()
        
        response = self.client.post(
            "/api/v1/courses/enrollments/",
            {"course_slot": self.slot_ai.pk, "student": student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_v2_enrollment_allows_valid_student(self):
        student = make_student("202710002")
        student.student_profile.curriculum = self.curriculum
        student.student_profile.save()
        
        Enrollment.objects.create(
            course_slot=self.slot_algo, student=student.student_profile,
            grade=80, status="completed", academic_year="2025/2026"
        )
        response = self.client.post(
            "/api/v1/courses/enrollments/",
            {"course_slot": self.slot_ai.pk, "student": student.student_profile.pk, "academic_year": "2025/2026"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# New: POST /api/v1/courses/{code}/add-prerequisite/
# ---------------------------------------------------------------------------


class TestAddPrerequisiteAction(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO_T10_B")
        self.ai = make_course(self.admin, "AI_T10_B")

    def test_admin_can_add_prerequisite(self):
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(self.algo.course_code, self.ai.prerequisites.values_list("course_code", flat=True))

    def test_add_prerequisite_response_contains_prerequisites_list(self):
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.algo.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("prerequisites", response.data)

    def test_add_self_as_prerequisite_returns_400(self):
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": self.ai.course_code},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_add_nonexistent_prerequisite_returns_400(self):
        response = self.client.post(
            add_prereq_url(self.ai.course_code),
            {"prerequisite": "DOES_NOT_EXIST"},
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_admin_cannot_add_prerequisite_returns_403(self):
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
# New: DELETE /api/v1/courses/{code}/remove-prerequisite/
# ---------------------------------------------------------------------------


class TestRemovePrerequisiteAction(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO_T10_C")
        self.ai = make_course(self.admin, "AI_T10_C")
        self.ai.prerequisites.add(self.algo)

    def test_admin_can_remove_prerequisite(self):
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
        math = make_course(self.admin, "MATH_T10_C")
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
# New: GET /api/v1/courses/{code}/prerequisites/
# ---------------------------------------------------------------------------


class TestListPrerequisitesAction(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO_T10_D")
        self.math = make_course(self.admin, "MATH_T10_D")
        self.ai = make_course(self.admin, "AI_T10_D")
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
        student = make_student("202710012")
        curriculum, level = setup_curriculum(self.dept)
        student.student_profile.curriculum = curriculum
        student.student_profile.save()
        
        slot_ai = CourseSlot.objects.create(
            curriculum_level=level, type="REQUIRED", course=self.ai, semester="1"
        )
        Enrollment.objects.create(
            course_slot=slot_ai,
            student=student.student_profile,
            status="active",
            academic_year="2025/2026"
        )
        response = self.client.get(
            list_prereq_url(self.ai.course_code),
            **auth_header(student),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class TestEligibleCoursesEndpoint(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.student = make_student("202800001")
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        # Prerequisites
        self.algo = make_course(self.admin, "ALGO_T10_Z")
        self.ai = make_course(self.admin, "AI_T10_Z")
        self.ai.prerequisites.add(self.algo)
        
        # Course slots
        self.slot_algo = CourseSlot.objects.create(
            curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1"
        )
        self.slot_ai = CourseSlot.objects.create(
            curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2"
        )

    def test_eligible_courses_returns_detailed_information(self):
        # Student is eligible for ALGO since it has no prerequisites.
        # Student is NOT eligible for AI since they haven't passed ALGO.
        url = "/api/v1/courses/eligible-courses/"
        response = self.client.get(url, **auth_header(self.student))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        req_slots = response.data["eligible_required"]
        self.assertEqual(len(req_slots), 1)
        
        slot_data = req_slots[0]
        self.assertEqual(slot_data["slot_id"], self.slot_algo.pk)
        self.assertEqual(slot_data["course_code"], self.algo.course_code)
        self.assertEqual(slot_data["course_name"], self.algo.course_name)
        self.assertEqual(slot_data["credit_hours"], self.algo.credit_hours)
        self.assertEqual(slot_data["description"], self.algo.description)
        self.assertEqual(slot_data["prerequisites"], [])
        
        # Now complete ALGO and check if AI is eligible and displays prerequisites
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            status="completed",
            grade=90,
            academic_year="2025/2026"
        )
        self.student.student_profile.refresh_gpa()
        
        response = self.client.get(url, **auth_header(self.student))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        req_slots = response.data["eligible_required"]
        self.assertEqual(len(req_slots), 1)
        
        slot_data = req_slots[0]
        self.assertEqual(slot_data["slot_id"], self.slot_ai.pk)
        self.assertEqual(slot_data["course_code"], self.ai.course_code)
        self.assertEqual(slot_data["prerequisites"], [self.algo.course_code])


# Retired as part of v1/v2 consolidation — kept for rollback reference
# class TestV1CourseHasNoPrerequisiteActions(TestCase):
#     def setUp(self):
#         self.dept = make_department()
#         self.admin = make_admin()
#         self.client = APIClient()
#         self.algo = make_course(self.admin, "ALGO_T10_E")
#         self.ai = make_course(self.admin, "AI_T10_E")
# 
#     def test_v1_add_prerequisite_action_not_found(self):
#         response = self.client.post(
#             f"/api/v1/courses/{self.ai.course_code}/add-prerequisite/",
#             {"prerequisite": self.algo.course_code},
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
# 
#     def test_v1_remove_prerequisite_action_not_found(self):
#         response = self.client.delete(
#             f"/api/v1/courses/{self.ai.course_code}/remove-prerequisite/",
#             {"prerequisite": self.algo.course_code},
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
