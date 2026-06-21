from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_faculty, make_student
from courses.models import Course, Enrollment


def make_course(admin, dept, code: str, credit_hours: int = 3, semester: int = 1) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
        department=dept,
        semester=semester,
    )


class TestDepartmentCoursesEndpoint(TestCase):
    """Tests for GET /api/v2/departments/{department_code}/courses/"""

    def setUp(self):
        self.dept_cs = make_department(code="CS", name="Computer Science")
        self.dept_math = make_department(code="MATH", name="Mathematics")
        self.admin = make_admin()
        self.client = APIClient()
        
        self.cs101 = make_course(self.admin, self.dept_cs, "CS101", semester=1)
        self.cs201 = make_course(self.admin, self.dept_cs, "CS201", semester=2)
        self.math101 = make_course(self.admin, self.dept_math, "MATH101", semester=1)
        
        # Add prerequisite to CS201
        self.cs201.prerequisites.add(self.cs101)

    def test_list_department_courses(self):
        """Returns department courses only."""
        response = self.client.get(
            f"/api/v2/accounts/departments/{self.dept_cs.code}/courses/",
            **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        codes = [c["course_code"] for c in response.data]
        self.assertIn("cs101", codes)
        self.assertIn("cs201", codes)
        self.assertNotIn("math101", codes)

    def test_list_department_courses_returns_prerequisites_correctly(self):
        """Returns prerequisites correctly in flat list."""
        response = self.client.get(
            f"/api/v2/accounts/departments/{self.dept_cs.code}/courses/",
            **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        course_map = {c["course_code"]: c for c in response.data}
        self.assertEqual(course_map["cs101"]["prerequisites"], [])
        self.assertEqual(course_map["cs201"]["prerequisites"], ["cs101"])

    def test_list_department_courses_nonexistent_returns_404(self):
        response = self.client.get(
            "/api/v2/accounts/departments/NONEXIST/courses/",
            **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_list_department_courses_case_insensitive_url(self):
        response = self.client.get(
            f"/api/v2/accounts/departments/{self.dept_cs.code.lower()}/courses/",
            **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)


class TestEligibleCoursesEndpoint(TestCase):
    """Tests for GET /api/v2/courses/eligible-courses/"""

    def setUp(self):
        self.dept = make_department(code="CS", name="Computer Science")
        self.admin = make_admin()
        
        # We need courses
        self.cs101 = make_course(self.admin, self.dept, "CS101")
        self.cs102 = make_course(self.admin, self.dept, "CS102")
        self.cs201 = make_course(self.admin, self.dept, "CS201")
        self.cs202 = make_course(self.admin, self.dept, "CS202")
        
        # CS201 requires CS101
        self.cs201.prerequisites.add(self.cs101)
        
        # CS202 requires both CS101 and CS102
        self.cs202.prerequisites.add(self.cs101, self.cs102)
        
        # Student user
        self.student_user = make_student("202603111")
        self.student_profile = self.student_user.student_profile
        
        self.client = APIClient()

    def test_fresh_student_eligible_courses(self):
        """Fresh student should be eligible for courses with no prerequisites in their department."""
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # Can take CS101, CS102
        self.assertIn("cs101", eligible)
        self.assertIn("cs102", eligible)
        # Cannot take CS201, CS202 (prerequisites not satisfied)
        self.assertNotIn("cs201", eligible)
        self.assertNotIn("cs202", eligible)

    def test_student_with_prerequisites_completed(self):
        """Student with prerequisites completed is eligible for the dependent course."""
        # Complete CS101
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="completed",
            grade=85
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # CS101 is already completed, so not eligible anymore
        self.assertNotIn("cs101", eligible)
        # CS102 is eligible
        self.assertIn("cs102", eligible)
        # CS201 prerequisite (CS101) is completed, so eligible
        self.assertIn("cs201", eligible)
        # CS202 is missing CS102 prerequisite, so not eligible
        self.assertNotIn("cs202", eligible)

    def test_student_currently_enrolled_not_eligible(self):
        """Student currently enrolled in a course is not eligible for it."""
        # Active enrollment in CS101
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="active"
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # Active enrollment -> not eligible
        self.assertNotIn("cs101", eligible)

    def test_student_who_passed_course_not_eligible(self):
        """Student who already passed a course is not eligible to retake it."""
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="completed",
            grade=60  # Passing grade
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # Passed -> not eligible
        self.assertNotIn("cs101", eligible)

    def test_student_who_failed_course_is_eligible_to_retake(self):
        """Student who failed a course (grade < 50) is eligible to retake it."""
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="completed",
            grade=45  # Failed grade (<50)
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # Failed -> eligible to retake
        self.assertIn("cs101", eligible)

    def test_failed_prerequisite_does_not_satisfy(self):
        """A failed prerequisite does not allow enrolling in the dependent course."""
        # Fail CS101
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="completed",
            grade=45
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # CS101 is eligible to retake
        self.assertIn("cs101", eligible)
        # CS201 is NOT eligible because CS101 is failed (prerequisite not satisfied)
        self.assertNotIn("cs201", eligible)

    def test_multi_prerequisite_scenarios(self):
        """A course with multiple prerequisites is only eligible when all are passed."""
        # Complete CS101
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs101,
            status="completed",
            grade=80
        )
        # Complete CS102
        Enrollment.objects.create(
            student=self.student_profile,
            course=self.cs102,
            status="completed",
            grade=90
        )
        
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.student_user)
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        eligible = [c["course_code"] for c in response.data["eligible_courses"]]
        # Both prerequisites met -> CS202 is eligible
        self.assertIn("cs202", eligible)

    def test_security_access_restrictions(self):
        """Unauthenticated requests are blocked (401), non-students are forbidden (403)."""
        # 1. Unauthenticated
        response = self.client.get("/api/v2/courses/eligible-courses/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        
        # 2. Non-student (e.g. admin)
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(self.admin)
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        
        # 3. Faculty
        faculty = make_faculty("DR801")
        response = self.client.get(
            "/api/v2/courses/eligible-courses/",
            **auth_header(faculty)
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
