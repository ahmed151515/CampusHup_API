from django.test import TestCase
from rest_framework.test import APIClient

from accounts.tests import auth_header, make_admin, make_department, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


class TestV1Contracts(TestCase):
    """Lock the v1 response contract for fields most likely to drift."""

    def setUp(self):
        self.client = APIClient()
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202799001")
        self.course = Course.objects.create(
            created_by=self.admin,
            course_code="csv1contract",
            course_name="V1 Contract Course",
            description="",
            credit_hours=3,
        )
        
        # Setup Curriculum & CourseSlot for enrollment
        self.curriculum = Curriculum.objects.create(
            department=self.dept,
            name="V1 Contract Curriculum",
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
        self.slot = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.course,
            semester="1",
        )
        self.student.student_profile.curriculum = self.curriculum
        self.student.student_profile.save()

        Enrollment.objects.create(
            student=self.student.student_profile,
            course_slot=self.slot,
            status="completed",
            grade=97,
            academic_year="2025/2026",
        )

    def test_v1_course_detail_shape_unchanged(self):
        response = self.client.get(
            f"/api/v1/courses/{self.course.course_code}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.data.keys()),
            {
                "course_code",
                "course_name",
                "description",
                "credit_hours",
                "is_active",
                "created_at",
                "updated_at",
                "created_by",
                "prerequisites",
            },
        )

    def test_v1_student_detail_shape_unchanged(self):
        response = self.client.get(
            f"/api/v1/accounts/students/{self.student.college_id}/",
            **auth_header(self.admin),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.data.keys()),
            {
                "college_id",
                "department",
                "first_name",
                "last_name",
                "email",
                "student_profile",
            },
        )

    # Retired as part of v1/v2 consolidation — kept for rollback reference
    # def test_v1_enrollment_grade_stays_letter_based(self):
    #     response = self.client.get(
    #         f"/api/v1/courses/{self.course.course_code}/enrollments/",
    #         **auth_header(self.admin),
    #     )
    #     self.assertEqual(response.status_code, 200)
    #     self.assertEqual(response.data[0]["grade"], "A+")
