from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import Department
from accounts.tests import make_department, make_faculty, make_student
from courses.models import Course, CourseFaculty, Enrollment
from assignments.models import Assignment, Submission
from django.utils import timezone
import datetime

class AssignmentsDataLeakageTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.department = make_department(code="CS", name="Computer Science")
        
        # Course 1 setup
        self.course1 = Course.objects.create(
            course_code="CS101", course_name="Intro to CS", credit_hours=3, department=self.department, semester=1
        )
        self.faculty1_user = make_faculty("F1")
        self.faculty1 = self.faculty1_user.faculty_profile
        CourseFaculty.objects.create(course=self.course1, faculty=self.faculty1, role="lecturer")

        # Course 2 setup
        self.course2 = Course.objects.create(
            course_code="CS102", course_name="Data Structures", credit_hours=3, department=self.department, semester=2
        )
        self.faculty2_user = make_faculty("F2")
        self.faculty2 = self.faculty2_user.faculty_profile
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
        self.student_user = make_student("S1")
        self.student = self.student_user.student_profile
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

    def test_assigned_faculty_can_list_course_submissions(self):
        self.client.force_authenticate(user=self.faculty1_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

    def test_unassigned_faculty_cannot_list_course_submissions_returns_403(self):
        self.client.force_authenticate(user=self.faculty2_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 403)

