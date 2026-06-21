import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import Department, StudentProfile, User
from courses.models import Course, Enrollment
from chatbot.views import build_academic_context


class BuildAcademicContextTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Computer Science", code="CS")
        self.student_user = User.objects.create_user(
            email='student@example.com',
            password='testpassword123',
            college_id='202603001',
            role='student',
            department=self.department
        )
        StudentProfile.objects.create(user=self.student_user, join_date_year=2023)
        self.cs101 = Course.objects.create(course_code="cs101", course_name="Intro to CS", credit_hours=3, department=self.department, semester=1)
        self.cs102 = Course.objects.create(course_code="cs102", course_name="OOP", credit_hours=3, department=self.department, semester=1)
        self.cs102.prerequisites.add(self.cs101)

    def test_fresh_student_context_contains_eligible_courses(self):
        ctx = json.loads(build_academic_context(self.student_user))
        self.assertEqual(ctx["student_profile"]["college_id"], "202603001")
        self.assertEqual(ctx["department"]["code"], "CS")
        self.assertEqual(len(ctx["completed_courses"]), 0)
        self.assertEqual(len(ctx["current_courses"]), 0)
        self.assertIn("cs101", ctx["eligible_courses"])
        self.assertNotIn("cs102", ctx["eligible_courses"]) # missing prereq
        self.assertEqual(len(ctx["department_courses"]), 2)

    def test_advanced_student_context(self):
        Enrollment.objects.create(
            student=self.student_user.student_profile,
            course=self.cs101,
            status="completed",
            grade=85
        )
        self.student_user.student_profile.refresh_gpa()

        ctx = json.loads(build_academic_context(self.student_user))
        self.assertEqual(len(ctx["completed_courses"]), 1)
        self.assertEqual(ctx["completed_courses"][0]["course_code"], "cs101")
        self.assertEqual(ctx["completed_courses"][0]["grade"], 85)
        self.assertEqual(ctx["gpa"], 3.3) # 85 -> 3.3 points
        self.assertNotIn("cs101", ctx["eligible_courses"]) # Already passed
        self.assertIn("cs102", ctx["eligible_courses"]) # Prereq met


class AdvisorIntegrationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('v1:advisor_view')
        self.department = Department.objects.create(name="Computer Science", code="CS")
        
        self.student_user = User.objects.create_user(
            email='student@example.com',
            password='testpassword123',
            college_id='202603001',
            role='student',
            department=self.department
        )
        StudentProfile.objects.create(user=self.student_user, join_date_year=2023)

        self.faculty_user = User.objects.create_user(
            email='faculty@example.com',
            password='testpassword123',
            college_id='DR001',
            role='faculty',
            department=self.department
        )
        
        self.cs101 = Course.objects.create(course_code="cs101", course_name="Intro to CS", credit_hours=3, department=self.department, semester=1)
        self.cs102 = Course.objects.create(course_code="cs102", course_name="OOP", credit_hours=3, department=self.department, semester=1)
        self.cs102.prerequisites.add(self.cs101)

    def test_anonymous_user_rejected(self):
        response = self.client.post(self.url, {"message": "Hi"})
        self.assertEqual(response.status_code, 401)

    def test_faculty_rejected(self):
        self.client.force_authenticate(user=self.faculty_user)
        response = self.client.post(self.url, {"message": "Hi"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["detail"], "Only students can consult the academic advisor.")

    def test_empty_message_rejected(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.post(self.url, {})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data["detail"], "Message is required.")

    @patch('AI.Advisor.genai.Client')
    def test_fresh_student_advisor(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value.text = "You should start with CS101."
        self.client.force_authenticate(user=self.student_user)
        
        response = self.client.post(self.url, {"message": "What should I take?"})
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "You should start with CS101.")

    @patch('AI.Advisor.genai.Client')
    def test_advanced_student_advisor(self, mock_client_class):
        mock_client = mock_client_class.return_value
        mock_client.models.generate_content.return_value.text = "You are ready for CS102."
        
        # Mark CS101 completed
        Enrollment.objects.create(
            student=self.student_user.student_profile,
            course=self.cs101,
            status="completed",
            grade=85
        )
        # Update GPA
        self.student_user.student_profile.refresh_gpa()

        self.client.force_authenticate(user=self.student_user)
        
        response = self.client.post(self.url, {"message": "I passed CS101. Now what?"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "You are ready for CS102.")
