from django.test import TestCase
from rest_framework.test import APITestCase
from django.utils import timezone
from django.core.cache import cache
import datetime

from accounts.models import User, FacultyProfile, StudentProfile, Department
from courses.models import Course, Enrollment, CourseFaculty
from attendances.models import AttendanceSession, Attendance


class SharedAttendanceSetup:
    def setUp(self):
        super().setUp()
        cache.clear()
        
        self.department = Department.objects.create(name="Computer Science", code="CS")
        
        self.faculty_user = User.objects.create_user(
            email="faculty@example.com", password="pass", college_id="FAC1", role="faculty", department=self.department
        )
        self.faculty_profile = FacultyProfile.objects.create(user=self.faculty_user)
        
        self.student1_user = User.objects.create_user(
            email="student1@example.com", password="pass", college_id="STU1", role="student", department=self.department
        )
        self.student1_profile = StudentProfile.objects.create(user=self.student1_user, join_date_year=2024)
        
        self.student2_user = User.objects.create_user(
            email="student2@example.com", password="pass", college_id="STU2", role="student", department=self.department
        )
        self.student2_profile = StudentProfile.objects.create(user=self.student2_user, join_date_year=2024)
        
        self.admin_user = User.objects.create_user(
            email="admin@example.com", password="pass", college_id="ADMIN", role="admin", is_staff=True, department=self.department
        )
        
        self.course = Course.objects.create(
            course_code="CS101", course_name="Intro to CS", credit_hours=3, department=self.department, semester=1
        )
        CourseFaculty.objects.create(course=self.course, faculty=self.faculty_profile, role="lecturer")
        
        self.enrollment1 = Enrollment.objects.create(course=self.course, student=self.student1_profile)
        self.enrollment2 = Enrollment.objects.create(course=self.course, student=self.student2_profile)

    def tearDown(self):
        cache.clear()
        super().tearDown()

    def create_session(self):
        return AttendanceSession.start_session(
            course=self.course.course_code,
            user=self.faculty_profile
        )

    def create_expired_session(self):
        session = self.create_session()
        session.end_at = timezone.now() - datetime.timedelta(minutes=5)
        session.save(update_fields=['end_at'])
        return session

    def set_cache(self, code, session_id):
        cache.set(f"attendances_session_{code}", session_id, timeout=600)


class AttendanceTestCase(SharedAttendanceSetup, TestCase):
    pass


class AttendanceAPITestCase(SharedAttendanceSetup, APITestCase):
    pass
