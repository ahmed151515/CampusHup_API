from django.test import TestCase
from rest_framework.test import APIClient
from django.utils import timezone
import datetime

from accounts.models import User, FacultyProfile, StudentProfile, Department
from courses.models import Course, CourseFaculty, Enrollment
from assignments.models import Assignment
from quiz.models import Quiz, Question
from attendances.models import Attendance, AttendanceSession
from contents.models import Material


class BasePermissionTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # 1. Department
        self.department = Department.objects.create(name="Computer Science", code="CS")

        # 2. Admin User
        self.admin_user = User.objects.create_user(
            email="admin@example.com",
            password="pass",
            college_id="ADMIN1",
            role="admin",
            is_staff=True,
            department=self.department,
        )

        # 3. Courses
        self.course1 = Course.objects.create(
            course_code="CS101",
            course_name="Intro to CS",
            credit_hours=3,
            department=self.department,
            semester=1,
        )
        self.course2 = Course.objects.create(
            course_code="CS102",
            course_name="Data Structures",
            credit_hours=3,
            department=self.department,
            semester=2,
        )

        # 4. Faculty
        self.faculty1_user = User.objects.create_user(
            email="f1@example.com",
            password="pass",
            college_id="F1",
            role="faculty",
            department=self.department,
        )
        self.faculty1 = FacultyProfile.objects.create(user=self.faculty1_user)
        CourseFaculty.objects.create(
            course=self.course1, faculty=self.faculty1, role="lecturer"
        )

        self.faculty2_user = User.objects.create_user(
            email="f2@example.com",
            password="pass",
            college_id="F2",
            role="faculty",
            department=self.department,
        )
        self.faculty2 = FacultyProfile.objects.create(user=self.faculty2_user)
        CourseFaculty.objects.create(
            course=self.course2, faculty=self.faculty2, role="lecturer"
        )

        # 5. Students
        self.student1_user = User.objects.create_user(
            email="s1@example.com",
            password="pass",
            college_id="S1",
            role="student",
            department=self.department,
        )
        self.student1 = StudentProfile.objects.create(
            user=self.student1_user, join_date_year=2024
        )
        Enrollment.objects.create(course=self.course1, student=self.student1)

        self.student2_user = User.objects.create_user(
            email="s2@example.com",
            password="pass",
            college_id="S2",
            role="student",
            department=self.department,
        )
        self.student2 = StudentProfile.objects.create(
            user=self.student2_user, join_date_year=2024
        )
        Enrollment.objects.create(course=self.course2, student=self.student2)

        # 6. Resources for Course 1
        self.assignment1 = Assignment.objects.create(
            course=self.course1,
            created_by=self.faculty1,
            title="Assignment 1",
            description="Test assignment",
            due_date=timezone.now() + datetime.timedelta(days=10),
            max_grade=10.0,
        )

        self.attendance_session1 = AttendanceSession.start_session(
            course=self.course1.course_code,
            user=self.faculty1
        )
        Attendance.objects.filter(
            session=self.attendance_session1, student=self.student1
        ).update(is_present=True)
        self.attendance1 = Attendance.objects.get(session=self.attendance_session1, student=self.student1)

        # Helper clients
        self.admin_client = APIClient()
        self.admin_client.force_authenticate(user=self.admin_user)

        self.faculty1_client = APIClient()
        self.faculty1_client.force_authenticate(user=self.faculty1_user)

        self.faculty2_client = APIClient()
        self.faculty2_client.force_authenticate(user=self.faculty2_user)

        self.student1_client = APIClient()
        self.student1_client.force_authenticate(user=self.student1_user)

        self.student2_client = APIClient()
        self.student2_client.force_authenticate(user=self.student2_user)
