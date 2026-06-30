import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import Department, StudentProfile, User
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot
from chatbot.views import build_academic_context


class BuildAcademicContextTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Computer Science", code="CS")
        self.student_user = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            college_id="202603001",
            role="student",
            department=self.department,
        )
        StudentProfile.objects.create(user=self.student_user, join_date_year=2023)
        self.cs101 = Course.objects.create(
            course_code="cs101",
            course_name="Intro to CS",
            credit_hours=3,
        )
        self.cs102 = Course.objects.create(
            course_code="cs102",
            course_name="OOP",
            credit_hours=3,
        )
        self.cs102.prerequisites.add(self.cs101)

        # Shared Curriculum Setup
        self.curriculum = Curriculum.objects.create(
            department=self.department,
            name="Test Curriculum",
            catalog_year=2025,
            graduation_min_credits=120,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.level = CurriculumLevel.objects.create(
            curriculum=self.curriculum,
            level_number=1,
            min_credits=0,
        )
        self.student_user.student_profile.curriculum = self.curriculum
        self.student_user.student_profile.save()

        self.slot101 = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.cs101,
            semester="1",
        )
        self.slot102 = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.cs102,
            semester="1",
        )

    def test_fresh_student_context_contains_eligible_courses(self):
        ctx = json.loads(build_academic_context(self.student_user))
        self.assertEqual(ctx["student"]["college_id"], "202603001")
        self.assertEqual(ctx["curriculum"]["name"], "Test Curriculum")
        self.assertEqual(len(ctx["completed_courses"]), 0)
        self.assertEqual(len(ctx["active_enrollments"]), 0)
        eligible_required_codes = [c["course_code"] for c in ctx["eligible_required_courses"]]
        self.assertIn("cs101", eligible_required_codes)
        self.assertNotIn("cs102", eligible_required_codes)

    def test_advanced_student_context(self):
        Enrollment.objects.create(
            course_slot=self.slot101,
            student=self.student_user.student_profile,
            status="completed",
            grade=85,
            academic_year="2025/2026",
        )
        self.student_user.student_profile.refresh_gpa()

        ctx = json.loads(build_academic_context(self.student_user))
        self.assertEqual(len(ctx["completed_courses"]), 1)
        self.assertEqual(ctx["completed_courses"][0]["course_slot__course__course_code"], "cs101")
        self.assertEqual(ctx["student"]["gpa"], 3.3)  # 85 -> 3.3 points
        eligible_required_codes = [c["course_code"] for c in ctx["eligible_required_courses"]]
        self.assertNotIn("cs101", eligible_required_codes)  # Already passed
        self.assertIn("cs102", eligible_required_codes)  # Prereq met


class AdvisorIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse("v1:advisor_view")
        self.department = Department.objects.create(name="Computer Science", code="CS")

        self.student_user = User.objects.create_user(
            email="student@example.com",
            password="testpassword123",
            college_id="202603001",
            role="student",
            department=self.department,
        )
        StudentProfile.objects.create(user=self.student_user, join_date_year=2023)

        self.faculty_user = User.objects.create_user(
            email="faculty@example.com",
            password="testpassword123",
            college_id="DR001",
            role="faculty",
            department=self.department,
        )

        self.cs101 = Course.objects.create(
            course_code="cs101",
            course_name="Intro to CS",
            credit_hours=3,
        )
        self.cs102 = Course.objects.create(
            course_code="cs102",
            course_name="OOP",
            credit_hours=3,
        )
        self.cs102.prerequisites.add(self.cs101)

        # Shared Curriculum Setup
        self.curriculum = Curriculum.objects.create(
            department=self.department,
            name="Test Curriculum Integration",
            catalog_year=2025,
            graduation_min_credits=120,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.level = CurriculumLevel.objects.create(
            curriculum=self.curriculum,
            level_number=1,
            min_credits=0,
        )
        self.student_user.student_profile.curriculum = self.curriculum
        self.student_user.student_profile.save()

        self.slot101 = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.cs101,
            semester="1",
        )
        self.slot102 = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.cs102,
            semester="1",
        )

    def test_anonymous_user_rejected(self):
        response = self.client.post(self.url, {"message": "Hi"})
        self.assertEqual(response.status_code, 401)

    def test_faculty_rejected(self):
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.post(self.url, {"message": "Hi"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.data["detail"], "Only students can consult the academic advisor."
        )

    def test_empty_message_rejected(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["detail"], "Message is required.")

    @patch("AI.Advisor.genai.Client")
    def test_fresh_student_advisor(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value.text = (
            "You should start with CS101."
        )
        self.client.force_authenticate(user=self.student_user)

        response = self.client.post(self.url, {"message": "What should I take?"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "You should start with CS101.")

    @patch("AI.Advisor.genai.Client")
    def test_advanced_student_advisor(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value.text = (
            "You are ready for CS102."
        )

        # Mark CS101 completed
        Enrollment.objects.create(
            course_slot=self.slot101,
            student=self.student_user.student_profile,
            status="completed",
            grade=85,
            academic_year="2025/2026",
        )
        # Update GPA
        self.student_user.student_profile.refresh_gpa()

        self.client.force_authenticate(user=self.student_user)

        response = self.client.post(self.url, {"message": "I passed CS101. Now what?"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "You are ready for CS102.")
