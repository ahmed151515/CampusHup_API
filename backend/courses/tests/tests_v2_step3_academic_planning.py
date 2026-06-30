from django.test import TestCase
from accounts.tests import make_admin, make_department, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot
from courses.services.eligibility import get_eligible_required_slots, get_eligible_elective_slots

def make_course(admin, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
    )

class TestEligibilityService(TestCase):
    def setUp(self):
        self.dept = make_department(code="CS", name="Computer Science")
        self.admin = make_admin()
        
        self.cs101 = make_course(self.admin, "CS101")
        self.cs102 = make_course(self.admin, "CS102")
        self.cs201 = make_course(self.admin, "CS201")
        
        # CS201 requires CS101
        self.cs201.prerequisites.add(self.cs101)
        
        self.student_user = make_student("202603111")
        self.student_profile = self.student_user.student_profile
        
        self.curriculum = Curriculum.objects.create(
            department=self.dept, name="Test Curriculum", catalog_year=2025,
            graduation_min_credits=120, max_credits_per_semester=18, max_credits_per_summer=6
        )
        self.level1 = CurriculumLevel.objects.create(curriculum=self.curriculum, level_number=1, min_credits=0)
        
        self.slot_cs101 = CourseSlot.objects.create(curriculum_level=self.level1, type="REQUIRED", course=self.cs101, semester="1")
        self.slot_cs201 = CourseSlot.objects.create(curriculum_level=self.level1, type="REQUIRED", course=self.cs201, semester="2")
        
        self.slot_elective = CourseSlot.objects.create(curriculum_level=self.level1, type="ELECTIVE", semester="2")
        self.slot_elective.eligible_courses.add(self.cs102)

    def test_no_curriculum_assigned_returns_empty_or_raises(self):
        """Student with curriculum = None -> service must return empty list or raise ValueError"""
        self.student_profile.curriculum = None
        self.student_profile.save()
        
        with self.assertRaises(ValueError):
            get_eligible_required_slots(self.student_profile)

    def test_student_no_prereqs_completed_returns_level1_required_slots_only(self):
        """Student with curriculum, no completed prereqs -> required slots returned without prereqs."""
        self.student_profile.curriculum = self.curriculum
        self.student_profile.save()
        
        req = get_eligible_required_slots(self.student_profile)
        # Should get cs101, but NOT cs201 because prereq cs101 is not completed
        self.assertIn(self.slot_cs101, req)
        self.assertNotIn(self.slot_cs201, req)

    def test_student_all_prereqs_complete_for_slot(self):
        """Student with curriculum, all prereqs complete -> slot returned."""
        self.student_profile.curriculum = self.curriculum
        self.student_profile.save()
        
        Enrollment.objects.create(
            student=self.student_profile,
            course_slot=self.slot_cs101,
            status="completed",
            grade=85,
            academic_year="2025/2026"
        )
        
        req = get_eligible_required_slots(self.student_profile)
        self.assertNotIn(self.slot_cs101, req)  # Already completed
        self.assertIn(self.slot_cs201, req)     # Prereq completed, so eligible

    def test_elective_slot_multiple_eligible_courses(self):
        """Elective slot with multiple eligible courses -> only those with prereqs met returned."""
        self.student_profile.curriculum = self.curriculum
        self.student_profile.save()
        
        # Make cs201 an elective too
        self.slot_elective.eligible_courses.add(self.cs201)
        
        elec = get_eligible_elective_slots(self.student_profile)
        self.assertEqual(len(elec), 1)
        avail = elec[0]["available_courses"]
        
        self.assertIn(self.cs102, avail)
        self.assertNotIn(self.cs201, avail)  # Prereq cs101 not met
