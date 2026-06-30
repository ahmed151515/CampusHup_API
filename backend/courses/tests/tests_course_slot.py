from django.test import TestCase
from django.core.exceptions import ValidationError

from accounts.models import User, Department
from courses.models import Curriculum, CurriculumLevel, CourseSlot, Course


class CourseSlotTests(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(code="03", name="cs")
        self.admin_user = User.objects.create_user(
            email="admin1@example.com", password="password", role="admin", department=self.dept, college_id="ADMIN01"
        )
        self.curriculum = Curriculum.objects.create(
            name="SE",
            department=self.dept,
            catalog_year=2025,
            graduation_min_credits=144,
            max_credits_per_semester=18,
            max_credits_per_summer=6,
        )
        self.level = CurriculumLevel.objects.create(
            curriculum=self.curriculum, level_number=1, min_credits=0
        )
        self.course1 = Course.objects.create(
            course_code="CS101",
            course_name="Intro to CS",
            credit_hours=3,
            is_active=True,
            created_by=self.admin_user,
        )
        self.course2 = Course.objects.create(
            course_code="CS102",
            course_name="Data Structures",
            credit_hours=3,
            is_active=True,
            created_by=self.admin_user,
        )

    def test_required_slot_with_no_course_is_valid(self):
        slot = CourseSlot(curriculum_level=self.level, type="REQUIRED", semester="1")
        # Should not raise validation error for missing course unless strictly enforced
        # Django model fields with null=True allow this. We verify it saves successfully.
        slot.save()
        self.assertIsNone(slot.course)

    def test_elective_slot_can_hold_multiple_eligible_courses(self):
        slot = CourseSlot.objects.create(
            curriculum_level=self.level, type="ELECTIVE", semester="1"
        )
        slot.eligible_courses.add(self.course1, self.course2)
        self.assertEqual(slot.eligible_courses.count(), 2)
        self.assertIn(self.course1, slot.eligible_courses.all())
        self.assertIn(self.course2, slot.eligible_courses.all())

    def test_eligible_course_add_duplicate_is_idempotent(self):
        slot = CourseSlot.objects.create(
            curriculum_level=self.level, type="ELECTIVE", semester="1"
        )
        slot.eligible_courses.add(self.course1)
        slot.eligible_courses.add(self.course1)
        self.assertEqual(slot.eligible_courses.count(), 1)
