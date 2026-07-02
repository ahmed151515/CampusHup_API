"""
Task 9 — v2 Serializers (CourseSerializerV2 with prerequisites)
================================================================
"""

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student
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


# ---------------------------------------------------------------------------
# plan_test: test_course_serializer_v2_contains_prerequisites
# ---------------------------------------------------------------------------


class TestCourseSerializerV2ContainsPrerequisites(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()

        self.algo = make_course(self.admin, "ALGO_T9_A")
        self.ai = make_course(self.admin, "AI_T9_A")
        self.ai.prerequisites.add(self.algo)

    def test_v2_course_list_contains_prerequisites_field(self):
        response = self.client.get("/api/v1/courses/", **auth_header(self.admin))
        self.assertEqual(response.status_code, 200)
        results = (
            response.data
            if isinstance(response.data, list)
            else response.data.get("results", [])
        )
        self.assertTrue(len(results) > 0)
        self.assertIn(
            "prerequisites",
            results[0],
            "v2 course list must include 'prerequisites' field",
        )

    def test_v2_course_detail_contains_prerequisites_field(self):
        response = self.client.get(
            f"/api/v1/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)

    def test_v2_course_detail_prerequisites_lists_correct_codes(self):
        response = self.client.get(
            f"/api/v1/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        prereq_data = response.data["prerequisites"]
        if prereq_data and isinstance(prereq_data[0], dict):
            codes = [p["course_code"] for p in prereq_data]
        else:
            codes = list(prereq_data)
        self.assertIn(self.algo.course_code, codes)

    def test_v2_course_detail_no_prerequisites_returns_empty_list(self):
        response = self.client.get(
            f"/api/v1/courses/{self.algo.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)
        self.assertEqual(list(response.data["prerequisites"]), [])


# ---------------------------------------------------------------------------
# plan_test: test_course_serializer_v1_has_no_prerequisites
# ---------------------------------------------------------------------------


# Retired as part of v1/v2 consolidation — kept for rollback reference
# class TestCourseSerializerV1HasNoPrerequisites(TestCase):
#     def setUp(self):
#         self.dept = make_department()
#         self.admin = make_admin()
#         self.client = APIClient()
#         self.algo = make_course(self.admin, "ALGO_T9_B")
#         self.ai = make_course(self.admin, "AI_T9_B")
#         self.ai.prerequisites.add(self.algo)
# 
#     def test_v1_course_list_has_no_prerequisites_field(self):
#         response = self.client.get("/api/v1/courses/", **auth_header(self.admin))
#         self.assertEqual(response.status_code, 200)
#         results = (
#             response.data
#             if isinstance(response.data, list)
#             else response.data.get("results", [])
#         )
#         self.assertTrue(len(results) > 0)
#         self.assertNotIn(
#             "prerequisites",
#             results[0],
#             "v1 course list must NOT expose 'prerequisites'",
#         )
# 
#     def test_v1_course_detail_has_no_prerequisites_field(self):
#         response = self.client.get(
#             f"/api/v1/courses/{self.ai.course_code}/",
#             **auth_header(self.admin),
#         )
#         self.assertEqual(response.status_code, 200)
#         self.assertNotIn("prerequisites", response.data)
# 
#     def test_v1_course_create_response_has_no_prerequisites_field(self):
#         response = self.client.post(
#             "/api/v1/courses/",
#             {
#                 "course_code": "NEW_T9_V1",
#                 "course_name": "New v1 Course",
#                 "description": "",
#                 "credit_hours": 3,
#             },
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertEqual(response.status_code, 201)
#         self.assertNotIn("prerequisites", response.data)


# ---------------------------------------------------------------------------
# plan_test: test_enrollment_serializer_v2_calls_validation
# ---------------------------------------------------------------------------


class TestEnrollmentSerializerV2CallsValidation(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202709001")

        self.algo = make_course(self.admin, "ALGO_T9_C")
        self.ai = make_course(self.admin, "AI_T9_C")
        self.ai.prerequisites.add(self.algo)
        
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()
        
        self.slot_algo = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.algo, semester="1")
        self.slot_ai = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.ai, semester="2")

    def test_v2_serializer_is_invalid_when_prerequisite_not_met(self):
        from courses.serializers import EnrollmentSerializer
        serializer = EnrollmentSerializer(data={
            "student": self.student.student_profile.pk,
            "course_slot": self.slot_ai.pk,
            "academic_year": "2025/2026"
        })
        self.assertFalse(
            serializer.is_valid(),
            "Serializer must be invalid when prerequisite not completed",
        )
        self.assertIn("course_slot", serializer.errors)

    def test_v2_serializer_is_valid_when_prerequisite_met(self):
        Enrollment.objects.create(
            course_slot=self.slot_algo,
            student=self.student.student_profile,
            grade=75,
            status="completed",
            academic_year="2025/2026"
        )
        from courses.serializers import EnrollmentSerializer
        serializer = EnrollmentSerializer(data={
            "student": self.student.student_profile.pk,
            "course_slot": self.slot_ai.pk,
            "academic_year": "2025/2026"
        })
        self.assertTrue(
            serializer.is_valid(),
            f"Serializer should be valid when prerequisites met. Errors: {serializer.errors}",
        )

    def test_v2_serializer_error_message_format(self):
        from courses.serializers import EnrollmentSerializer
        serializer = EnrollmentSerializer(data={
            "student": self.student.student_profile.pk,
            "course_slot": self.slot_ai.pk,
            "academic_year": "2025/2026"
        })
        serializer.is_valid()
        error_text = " ".join(str(e) for e in serializer.errors.get("course_slot", [])).lower()
        self.assertIn("prerequisite", error_text)
        self.assertIn(self.algo.course_code.lower(), error_text)

    def test_v2_partial_update_still_validates_prerequisites(self):
        free = make_course(self.admin, "FREE_T9_C")
        slot_free = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=free, semester="1")
        enrollment = Enrollment.objects.create(
            course_slot=slot_free,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        from courses.serializers import EnrollmentSerializer
        serializer = EnrollmentSerializer(
            enrollment,
            data={"course_slot": self.slot_ai.pk},
            partial=True,
        )
        self.assertFalse(
            serializer.is_valid(),
            "Partial update must still enforce prerequisites",
        )
        self.assertIn("course_slot", serializer.errors)


# Retired as part of v1/v2 consolidation — kept for rollback reference
# class TestEnrollmentSerializerV1DoesNotValidatePrerequisites(TestCase):
#     def setUp(self):
#         self.dept = make_department()
#         self.admin = make_admin()
#         self.student = make_student("202709002")
# 
#         self.algo = make_course(self.admin, "ALGO_T9_D")
#         self.ai = make_course(self.admin, "AI_T9_D")
#         self.ai.prerequisites.add(self.algo)
# 
#     def test_v1_serializer_is_valid_even_without_prerequisite(self):
#         from courses.serializers import EnrollmentSerializer
#         serializer = EnrollmentSerializer(data={
#             "student": self.student.student_profile.pk,
#         })
#         self.assertNotIn("course", serializer.errors if not serializer.is_valid() else {})
# 
#     def test_v1_endpoint_still_enrolls_without_prerequisites(self):
#         from rest_framework.test import APIClient
#         client = APIClient()
#         response = client.post(
#             f"/api/v1/courses/{self.ai.course_code}/enroll/",
#             {"student": self.student.student_profile.pk},
#             format="json",
#             **auth_header(self.admin),
#         )
#         self.assertIn(
#             response.status_code,
#             (200, 201),
#         )


# ---------------------------------------------------------------------------
# plan_test (Task 10): test_v2_course_detail_contains_prerequisites
# ---------------------------------------------------------------------------


class TestV2CourseDetailContainsPrerequisites(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, "ALGO_T9_E")
        self.ai = make_course(self.admin, "AI_T9_E")
        self.ai.prerequisites.add(self.algo)

    def test_v2_course_detail_prerequisites_field_is_list(self):
        response = self.client.get(
            f"/api/v1/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data["prerequisites"], list)

    def test_v2_course_list_all_items_have_prerequisites_field(self):
        response = self.client.get("/api/v1/courses/", **auth_header(self.admin))
        self.assertEqual(response.status_code, 200)
        results = (
            response.data
            if isinstance(response.data, list)
            else response.data.get("results", [])
        )
        for item in results:
            self.assertIn("prerequisites", item, f"Missing 'prerequisites' in: {item}")
