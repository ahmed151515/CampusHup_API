from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import User, FacultyProfile, StudentProfile, Department
from courses.models import Course, CourseFaculty, Enrollment
from assignments.models import Assignment, Submission
from django.utils import timezone
import datetime

class AssignmentsDataLeakageTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.department = Department.objects.create(name="Computer Science", code="CS")
        
        # Course 1 setup
        self.course1 = Course.objects.create(
            course_code="CS101", course_name="Intro to CS", credit_hours=3, department=self.department, semester=1
        )
        self.faculty1_user = User.objects.create_user(
            email="f1@example.com", password="pass", college_id="F1", role="faculty", department=self.department
        )
        self.faculty1 = FacultyProfile.objects.create(user=self.faculty1_user)
        CourseFaculty.objects.create(course=self.course1, faculty=self.faculty1, role="lecturer")

        # Course 2 setup
        self.course2 = Course.objects.create(
            course_code="CS102", course_name="Data Structures", credit_hours=3, department=self.department, semester=2
        )
        self.faculty2_user = User.objects.create_user(
            email="f2@example.com", password="pass", college_id="F2", role="faculty", department=self.department
        )
        self.faculty2 = FacultyProfile.objects.create(user=self.faculty2_user)
        CourseFaculty.objects.create(course=self.course2, faculty=self.faculty2, role="lecturer")

        # Assignment in Course 1
        self.assignment1 = Assignment.objects.create(
            course=self.course1,
            created_by=self.faculty1,
            title="Assignment 1",
            description="Test assignment",
            due_date=timezone.now() + datetime.timedelta(days=10),
            max_grade=10.0
        )

        # Student enrolled in Course 1
        self.student_user = User.objects.create_user(
            email="s1@example.com", password="pass", college_id="S1", role="student", department=self.department
        )
        self.student = StudentProfile.objects.create(user=self.student_user, join_date_year=2024)
        Enrollment.objects.create(course=self.course1, student=self.student)

        # Submission
        self.submission = Submission.objects.create(
            assignment=self.assignment1,
            student=self.student,
            file="dummy.pdf"
        )

        self.list_url = reverse("v1:submission-list", kwargs={
            "course_code": self.course1.course_code,
            "assignment_pk": self.assignment1.pk
        })

    def test_faculty1_can_see_course1_submissions(self):
        self.client.force_authenticate(user=self.faculty1_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

    def test_faculty2_cannot_see_course1_submissions(self):
        self.client.force_authenticate(user=self.faculty2_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 403)

