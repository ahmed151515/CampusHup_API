"""
Task 4 — Auto-Trigger refresh_gpa() via Signal
================================================
"""

from decimal import Decimal

from django.test import TestCase

from accounts.models import StudentProfile
from accounts.tests import make_admin, make_department, make_student
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def make_course(admin, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
    )


def setup_curriculum(dept):
    curriculum = Curriculum.objects.create(
        department=dept, name="Test Curriculum", catalog_year=2025,
        graduation_min_credits=120, max_credits_per_semester=18, max_credits_per_summer=6
    )
    level = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
    return curriculum, level


def fresh_gpa(student) -> Decimal:
    """Return the student's GPA as stored in the DB right now."""
    return StudentProfile.objects.get(pk=student.student_profile.pk).gpa


# ---------------------------------------------------------------------------
# plan_test: test_completed_enrollment_updates_gpa
# ---------------------------------------------------------------------------


class TestCompletedEnrollmentUpdatesGpa(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704001")
        self.course = make_course(self.admin, "CS_T4_C1")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_save_completed_enrollment_updates_gpa(self):
        assert fresh_gpa(self.student) == Decimal("0.00")

        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=95,
            status="completed",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == Decimal("4.00")

    def test_save_completed_enrollment_sets_correct_weighted_gpa(self):
        course2 = make_course(self.admin, "CS_T4_C2", credit_hours=4)
        slot2 = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=course2, semester="1")
        
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=95,
            status="completed",
            academic_year="2025/2026"
        )
        Enrollment.objects.create(
            course_slot=slot2,
            student=self.student.student_profile,
            grade=80,
            status="completed",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == Decimal("3.43")


# ---------------------------------------------------------------------------
# plan_test: test_active_enrollment_does_not_update_gpa
# ---------------------------------------------------------------------------


class TestActiveEnrollmentDoesNotUpdateGpa(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704002")
        self.course = make_course(self.admin, "CS_T4_A1")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_active_enrollment_does_not_change_gpa(self):
        initial_gpa = fresh_gpa(self.student)
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=95,
            status="active",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == initial_gpa

    def test_dropped_enrollment_does_not_change_gpa(self):
        initial_gpa = fresh_gpa(self.student)
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=95,
            status="dropped",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == initial_gpa

    def test_completed_enrollment_with_null_grade_does_not_change_gpa(self):
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=None,
            status="completed",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == Decimal("0.00")


# ---------------------------------------------------------------------------
# plan_test: test_grade_change_updates_gpa
# ---------------------------------------------------------------------------


class TestGradeChangeUpdatesGpa(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704003")
        self.course = make_course(self.admin, "CS_T4_G1")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")
        self.enrollment = Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=80,
            status="completed",
            academic_year="2025/2026"
        )

    def test_grade_change_from_80_to_95_updates_gpa(self):
        assert fresh_gpa(self.student) == Decimal("3.00")
        self.enrollment.grade = 95
        self.enrollment.save()
        assert fresh_gpa(self.student) == Decimal("4.00")

    def test_grade_change_to_lower_value_updates_gpa(self):
        assert fresh_gpa(self.student) == Decimal("3.00")
        self.enrollment.grade = 60
        self.enrollment.save()
        assert fresh_gpa(self.student) == Decimal("1.70")

    def test_status_change_from_active_to_completed_updates_gpa(self):
        course2 = make_course(self.admin, "CS_T4_G2", credit_hours=3)
        slot2 = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=course2, semester="1")
        active_enrollment = Enrollment.objects.create(
            course_slot=slot2,
            student=self.student.student_profile,
            grade=95,
            status="active",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == Decimal("3.00")
        active_enrollment.status = "completed"
        active_enrollment.save()
        assert fresh_gpa(self.student) == Decimal("3.50")


# ---------------------------------------------------------------------------
# Signal isolation — no v1 test should be broken by the signal
# ---------------------------------------------------------------------------


class TestSignalDoesNotBreakV1Tests(TestCase):
    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704004")
        self.course = make_course(self.admin, "CS_T4_V1")
        self.curriculum, self.level = setup_curriculum(self.dept)
        self.slot = CourseSlot.objects.create(curriculum_level=self.level, type="REQUIRED", course=self.course, semester="1")

    def test_signal_fires_on_orm_create(self):
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=75,
            status="completed",
            academic_year="2025/2026"
        )
        assert fresh_gpa(self.student) == Decimal("2.70")

    def test_signal_fires_on_orm_save(self):
        e = Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=None,
            status="active",
            academic_year="2025/2026"
        )
        e.grade = 90
        e.status = "completed"
        e.save()
        assert fresh_gpa(self.student) == Decimal("3.70")

    def test_multiple_students_signal_isolates_correctly(self):
        student2 = make_student("202704005")
        
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student.student_profile,
            grade=95,
            status="completed",
            academic_year="2025/2026"
        )
        assert fresh_gpa(student2) == Decimal("0.00")
        assert fresh_gpa(self.student) == Decimal("4.00")
