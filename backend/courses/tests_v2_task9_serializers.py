"""
Task 9 — v2 Serializers (CourseSerializerV2 with prerequisites)
================================================================

Tests for:
  1. `CourseSerializerV2` exposes `prerequisites` field
  2. v1 `CourseSerializer` does NOT expose `prerequisites`
  3. `EnrollmentSerializerV2` still enforces prerequisite validation
  4. v1 `EnrollmentSerializer` still does NOT validate prerequisites

All tests must FAIL until CourseSerializerV2 exists and is registered on the v2 router.

Plan reference: plan.md § Task 9
Test plan reference: plan_test.md § Task 9 — v2 Serializers
  (test_course_serializer_v2_contains_prerequisites,
   test_course_serializer_v1_has_no_prerequisites,
   test_enrollment_serializer_v2_calls_validation,
   test_enrollment_serializer_v1_does_not_validate_prerequisites)
"""

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student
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


# ---------------------------------------------------------------------------
# plan_test: test_course_serializer_v2_contains_prerequisites
# ---------------------------------------------------------------------------


class TestCourseSerializerV2ContainsPrerequisites(TestCase):
    """plan_test: test_course_serializer_v2_contains_prerequisites
    GET /api/v2/courses/{code}/ must include a `prerequisites` key.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()

        self.algo = make_course(self.admin, self.dept, "ALGO_T9_A")
        self.ai = make_course(self.admin, self.dept, "AI_T9_A")
        self.ai.prerequisites.add(self.algo)

    def test_v2_course_list_contains_prerequisites_field(self):
        """plan_test: test_course_serializer_v2_contains_prerequisites — list"""
        response = self.client.get("/api/v2/courses/", **auth_header(self.admin))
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
        """plan_test: test_course_serializer_v2_contains_prerequisites — detail"""
        response = self.client.get(
            f"/api/v2/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)

    def test_v2_course_detail_prerequisites_lists_correct_codes(self):
        """The prerequisites list must contain the correct prerequisite course code."""
        response = self.client.get(
            f"/api/v2/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        prereq_data = response.data["prerequisites"]
        # Accept either a list of codes (strings) or a list of dicts with course_code
        if prereq_data and isinstance(prereq_data[0], dict):
            codes = [p["course_code"] for p in prereq_data]
        else:
            codes = list(prereq_data)
        self.assertIn(self.algo.course_code, codes)

    def test_v2_course_detail_no_prerequisites_returns_empty_list(self):
        """A course with no prerequisites must return prerequisites: []"""
        response = self.client.get(
            f"/api/v2/courses/{self.algo.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("prerequisites", response.data)
        self.assertEqual(list(response.data["prerequisites"]), [])


# ---------------------------------------------------------------------------
# plan_test: test_course_serializer_v1_has_no_prerequisites
# ---------------------------------------------------------------------------


class TestCourseSerializerV1HasNoPrerequisites(TestCase):
    """plan_test: test_course_serializer_v1_has_no_prerequisites
    v1 course endpoints must NOT expose `prerequisites`.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T9_B")
        self.ai = make_course(self.admin, self.dept, "AI_T9_B")
        self.ai.prerequisites.add(self.algo)

    def test_v1_course_list_has_no_prerequisites_field(self):
        """plan_test: test_course_serializer_v1_has_no_prerequisites"""
        response = self.client.get("/api/v1/courses/", **auth_header(self.admin))
        self.assertEqual(response.status_code, 200)
        results = (
            response.data
            if isinstance(response.data, list)
            else response.data.get("results", [])
        )
        self.assertTrue(len(results) > 0)
        self.assertNotIn(
            "prerequisites",
            results[0],
            "v1 course list must NOT expose 'prerequisites'",
        )

    def test_v1_course_detail_has_no_prerequisites_field(self):
        response = self.client.get(
            f"/api/v1/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("prerequisites", response.data)

    def test_v1_course_create_response_has_no_prerequisites_field(self):
        """Creating via v1 must not expose prerequisites in the response."""
        from accounts.models import Department
        dept = Department.objects.first()
        response = self.client.post(
            "/api/v1/courses/",
            {
                "course_code": "NEW_T9_V1",
                "course_name": "New v1 Course",
                "description": "",
                "credit_hours": 3,
                "department": dept.code,
                "semester": 2,
            },
            format="json",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("prerequisites", response.data)


# ---------------------------------------------------------------------------
# plan_test: test_enrollment_serializer_v2_calls_validation
# ---------------------------------------------------------------------------


class TestEnrollmentSerializerV2CallsValidation(TestCase):
    """plan_test: test_enrollment_serializer_v2_calls_validation
    Direct serializer-level check: EnrollmentSerializerV2 raises
    when prerequisites are missing.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202709001")

        self.algo = make_course(self.admin, self.dept, "ALGO_T9_C")
        self.ai = make_course(self.admin, self.dept, "AI_T9_C")
        self.ai.prerequisites.add(self.algo)

    def test_v2_serializer_is_invalid_when_prerequisite_not_met(self):
        """plan_test: test_enrollment_serializer_v2_calls_validation"""
        from courses.serializers_v2 import EnrollmentSerializerV2
        serializer = EnrollmentSerializerV2(data={
            "student": self.student.student_profile.pk,
            "course": self.ai.course_code,
        })
        self.assertFalse(
            serializer.is_valid(),
            "Serializer must be invalid when prerequisite not completed",
        )
        self.assertIn("course", serializer.errors)

    def test_v2_serializer_is_valid_when_prerequisite_met(self):
        Enrollment.objects.create(
            course=self.algo,
            student=self.student.student_profile,
            grade=75,
            status="completed",
        )
        from courses.serializers_v2 import EnrollmentSerializerV2
        serializer = EnrollmentSerializerV2(data={
            "student": self.student.student_profile.pk,
            "course": self.ai.course_code,
        })
        self.assertTrue(
            serializer.is_valid(),
            f"Serializer should be valid when prerequisites met. Errors: {serializer.errors}",
        )

    def test_v2_serializer_error_message_format(self):
        """Error must be {"course": ["Missing prerequisite: <code>"]}"""
        from courses.serializers_v2 import EnrollmentSerializerV2
        serializer = EnrollmentSerializerV2(data={
            "student": self.student.student_profile.pk,
            "course": self.ai.course_code,
        })
        serializer.is_valid()
        error_text = " ".join(str(e) for e in serializer.errors.get("course", [])).lower()
        self.assertIn("prerequisite", error_text)
        self.assertIn(self.algo.course_code.lower(), error_text)

    def test_v2_partial_update_still_validates_prerequisites(self):
        free = make_course(self.admin, self.dept, "FREE_T9_C")
        enrollment = Enrollment.objects.create(
            course=free,
            student=self.student.student_profile,
            grade=None,
            status="active",
        )
        from courses.serializers_v2 import EnrollmentSerializerV2
        serializer = EnrollmentSerializerV2(
            enrollment,
            data={"course": self.ai.course_code},
            partial=True,
        )
        self.assertFalse(
            serializer.is_valid(),
            "Partial update must still enforce prerequisites",
        )
        self.assertIn("course", serializer.errors)


# ---------------------------------------------------------------------------
# plan_test: test_enrollment_serializer_v1_does_not_validate_prerequisites
# ---------------------------------------------------------------------------


class TestEnrollmentSerializerV1DoesNotValidatePrerequisites(TestCase):
    """plan_test: test_enrollment_serializer_v1_does_not_validate_prerequisites
    The v1 EnrollmentSerializer must never perform prerequisite validation.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202709002")

        self.algo = make_course(self.admin, self.dept, "ALGO_T9_D")
        self.ai = make_course(self.admin, self.dept, "AI_T9_D")
        self.ai.prerequisites.add(self.algo)
        # Deliberately NO completed enrollment in ALGO_T9_D

    def test_v1_serializer_is_valid_even_without_prerequisite(self):
        """plan_test: test_enrollment_serializer_v1_does_not_validate_prerequisites"""
        from courses.serializers import EnrollmentSerializer
        serializer = EnrollmentSerializer(data={
            "student": self.student.student_profile.pk,
        })
        # The v1 serializer accepts student alone (course comes from the URL in the view)
        # It must not raise any prerequisite error
        self.assertNotIn("course", serializer.errors if not serializer.is_valid() else {})

    def test_v1_endpoint_still_enrolls_without_prerequisites(self):
        """plan_test: test_enrollment_serializer_v1_does_not_validate_prerequisites — endpoint"""
        from rest_framework.test import APIClient
        client = APIClient()
        response = client.post(
            f"/api/v1/courses/{self.ai.course_code}/enroll/",
            {"student": self.student.student_profile.pk},
            format="json",
            **auth_header(self.admin),
        )
        self.assertIn(
            response.status_code,
            (200, 201),
            f"v1 must not check prerequisites. Got {response.status_code}: {response.data}",
        )


# ---------------------------------------------------------------------------
# plan_test (Task 10): test_v2_course_detail_contains_prerequisites
# ---------------------------------------------------------------------------


class TestV2CourseDetailContainsPrerequisites(TestCase):
    """plan_test: test_v2_course_detail_contains_prerequisites
    Endpoint-level test: GET /api/v2/courses/{code}/ returns prerequisites.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.client = APIClient()
        self.algo = make_course(self.admin, self.dept, "ALGO_T9_E")
        self.ai = make_course(self.admin, self.dept, "AI_T9_E")
        self.ai.prerequisites.add(self.algo)

    def test_v2_course_detail_prerequisites_field_is_list(self):
        response = self.client.get(
            f"/api/v2/courses/{self.ai.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data["prerequisites"], list)

    def test_v2_course_list_all_items_have_prerequisites_field(self):
        """Every item in the v2 course list must have prerequisites."""
        response = self.client.get("/api/v2/courses/", **auth_header(self.admin))
        self.assertEqual(response.status_code, 200)
        results = (
            response.data
            if isinstance(response.data, list)
            else response.data.get("results", [])
        )
        for item in results:
            self.assertIn("prerequisites", item, f"Missing 'prerequisites' in: {item}")
