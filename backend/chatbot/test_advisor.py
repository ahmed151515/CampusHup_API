import json
from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import Department, StudentProfile, User
from courses.models import Course, Enrollment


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

    @patch('chatbot.views.advisor_request')
    def test_fresh_student_advisor(self, mock_advisor):
        mock_advisor.return_value = "You should start with CS101."
        self.client.force_authenticate(user=self.student_user)
        
        response = self.client.post(self.url, {"message": "What should I take?"})
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["response"], "You should start with CS101.")
        
        # Verify context passed to AI
        args, _ = mock_advisor.call_args
        self.assertEqual(args[0], "What should I take?")
        
        context_dict = json.loads(args[1])
        self.assertEqual(context_dict["student_profile"]["college_id"], "202603001")
        self.assertEqual(context_dict["department"]["code"], "CS")
        self.assertEqual(len(context_dict["completed_courses"]), 0)
        self.assertEqual(len(context_dict["current_courses"]), 0)
        self.assertIn("cs101", context_dict["eligible_courses"])
        self.assertNotIn("cs102", context_dict["eligible_courses"]) # missing prereq
        self.assertEqual(len(context_dict["department_courses"]), 2)

    @patch('chatbot.views.advisor_request')
    def test_advanced_student_advisor(self, mock_advisor):
        mock_advisor.return_value = "You are ready for CS102."
        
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
        
        args, _ = mock_advisor.call_args
        context_dict = json.loads(args[1])
        
        self.assertEqual(len(context_dict["completed_courses"]), 1)
        self.assertEqual(context_dict["completed_courses"][0]["course_code"], "cs101")
        self.assertEqual(context_dict["completed_courses"][0]["grade"], 85)
        self.assertEqual(context_dict["gpa"], 3.3) # 85 -> 3.3 points
        self.assertNotIn("cs101", context_dict["eligible_courses"]) # Already passed
        self.assertIn("cs102", context_dict["eligible_courses"]) # Prereq met
