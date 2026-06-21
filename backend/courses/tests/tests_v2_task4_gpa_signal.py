"""
Task 4 — Auto-Trigger refresh_gpa() via Signal
================================================

Tests for the `post_save` receiver on `Enrollment` that automatically
calls `student.refresh_gpa()` whenever an enrollment with
`status='completed'` and a non-null grade is saved.

All tests must FAIL until the signal is wired in place.

Plan reference: plan.md § Task 4
Test plan reference: plan_test.md § Task 4 — GPA Signal
"""

from decimal import Decimal

from django.test import TestCase

from accounts.models import StudentProfile
from accounts.tests import make_admin, make_department, make_student
from courses.models import Course, Enrollment


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def make_course(admin, dept, code: str, credit_hours: int = 3) -> Course:
    return Course.objects.create(
        created_by=admin,
        course_code=code,
        course_name=f"Course {code}",
        description="",
        credit_hours=credit_hours,
        department=dept,
        semester=1,
    )


def enroll(course, student, grade=None, status="active") -> Enrollment:
    return Enrollment.objects.create(
        course=course,
        student=student.student_profile,
        grade=grade,
        status=status,
    )


def fresh_gpa(student) -> Decimal:
    """Return the student's GPA as stored in the DB right now."""
    return StudentProfile.objects.get(pk=student.student_profile.pk).gpa


# ---------------------------------------------------------------------------
# plan_test: test_completed_enrollment_updates_gpa
# ---------------------------------------------------------------------------


class TestCompletedEnrollmentUpdatesGpa(TestCase):
    """plan_test: test_completed_enrollment_updates_gpa
    Saving an Enrollment with status='completed' and a non-null grade must
    automatically update the student's GPA — without any explicit call to
    refresh_gpa().
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704001")
        self.course = make_course(self.admin, self.dept, "CS_T4_C1")

    def test_save_completed_enrollment_updates_gpa(self):
        """plan_test: test_completed_enrollment_updates_gpa
        GPA must be non-zero immediately after saving a completed enrollment.
        """
        assert fresh_gpa(self.student) == Decimal("0.00")  # baseline

        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=95,
            status="completed",
        )
        # Signal should have fired — GPA must be updated WITHOUT calling refresh_gpa() manually
        assert fresh_gpa(self.student) == Decimal("4.00")

    def test_save_completed_enrollment_sets_correct_weighted_gpa(self):
        """Signal fires with the right weighted calculation."""
        course2 = make_course(self.admin, self.dept, "CS_T4_C2", credit_hours=4)
        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=95,   # 4.0 × 3cr
            status="completed",
        )
        Enrollment.objects.create(
            course=course2,
            student=self.student.student_profile,
            grade=80,   # 3.0 × 4cr
            status="completed",
        )
        # (4.0*3 + 3.0*4) / 7 = 24/7 = 3.43
        assert fresh_gpa(self.student) == Decimal("3.43")


# ---------------------------------------------------------------------------
# plan_test: test_active_enrollment_does_not_update_gpa
# ---------------------------------------------------------------------------


class TestActiveEnrollmentDoesNotUpdateGpa(TestCase):
    """plan_test: test_active_enrollment_does_not_update_gpa
    Saving with status='active' must NOT trigger a GPA recalculation.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704002")
        self.course = make_course(self.admin, self.dept, "CS_T4_A1")

    def test_active_enrollment_does_not_change_gpa(self):
        """plan_test: test_active_enrollment_does_not_update_gpa"""
        initial_gpa = fresh_gpa(self.student)
        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=95,
            status="active",
        )
        assert fresh_gpa(self.student) == initial_gpa

    def test_dropped_enrollment_does_not_change_gpa(self):
        initial_gpa = fresh_gpa(self.student)
        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=95,
            status="dropped",
        )
        assert fresh_gpa(self.student) == initial_gpa

    def test_completed_enrollment_with_null_grade_does_not_change_gpa(self):
        """Completed but no grade yet — signal must NOT fire (or fire but produce 0.00)."""
        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=None,
            status="completed",
        )
        # With null grade the signal condition `grade is not None` is False — GPA stays 0.00
        assert fresh_gpa(self.student) == Decimal("0.00")


# ---------------------------------------------------------------------------
# plan_test: test_grade_change_updates_gpa
# ---------------------------------------------------------------------------


class TestGradeChangeUpdatesGpa(TestCase):
    """plan_test: test_grade_change_updates_gpa
    Updating an existing enrollment's grade (still completed) must recalculate GPA.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704003")
        self.course = make_course(self.admin, self.dept, "CS_T4_G1")
        self.enrollment = Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=80,   # 3.0
            status="completed",
        )

    def test_grade_change_from_80_to_95_updates_gpa(self):
        """plan_test: test_grade_change_updates_gpa (80 → 95)"""
        assert fresh_gpa(self.student) == Decimal("3.00")  # initial

        self.enrollment.grade = 95  # 4.0
        self.enrollment.save()

        assert fresh_gpa(self.student) == Decimal("4.00")

    def test_grade_change_to_lower_value_updates_gpa(self):
        """Grade change from 80 to 60 → GPA should drop."""
        assert fresh_gpa(self.student) == Decimal("3.00")  # initial (80→3.0)

        self.enrollment.grade = 60  # 1.7
        self.enrollment.save()

        assert fresh_gpa(self.student) == Decimal("1.70")

    def test_status_change_from_active_to_completed_updates_gpa(self):
        """Changing status from active to completed with a grade fires the signal."""
        course2 = make_course(self.admin, self.dept, "CS_T4_G2", credit_hours=3)
        active_enrollment = Enrollment.objects.create(
            course=course2,
            student=self.student.student_profile,
            grade=95,
            status="active",  # not counted yet
        )
        # GPA at this point: only the completed enrollment from setUp counts (80 → 3.00)
        assert fresh_gpa(self.student) == Decimal("3.00")

        # Now mark it completed
        active_enrollment.status = "completed"
        active_enrollment.save()

        # Both courses now completed: (3.0*3 + 4.0*3) / 6 = 21/6 = 3.50
        assert fresh_gpa(self.student) == Decimal("3.50")


# ---------------------------------------------------------------------------
# Signal isolation — no v1 test should be broken by the signal
# ---------------------------------------------------------------------------


class TestSignalDoesNotBreakV1Tests(TestCase):
    """Regression guard: the signal fires for both v1 and v2, but it must not
    cause any previously-passing v1 assertion to break.

    The key scenario: a v1 test creates a completed enrollment and then
    checks that `gpa` is still 0.00.  After Task 4, such an assertion
    would be WRONG.  But checking the existing tests.py confirms there is
    no such assertion — so this guard documents that expectation.
    """

    def setUp(self):
        self.dept = make_department()
        self.admin = make_admin()
        self.student = make_student("202704004")
        self.course = make_course(self.admin, self.dept, "CS_T4_V1")

    def test_signal_fires_on_orm_create(self):
        """Signal fires on ORM-level create (same path as v1 API POST enrollment)."""
        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=75,
            status="completed",
        )
        assert fresh_gpa(self.student) == Decimal("2.70")

    def test_signal_fires_on_orm_save(self):
        """Signal fires on ORM-level .save() (same path as v1 API PATCH enrollment)."""
        e = enroll(self.course, self.student, grade=None, status="active")
        e.grade = 90
        e.status = "completed"
        e.save()
        assert fresh_gpa(self.student) == Decimal("3.70")

    def test_multiple_students_signal_isolates_correctly(self):
        """Signal only recalculates the saved enrollment's student, not others."""
        student2 = make_student("202704005")
        course2 = make_course(self.admin, self.dept, "CS_T4_V2")

        Enrollment.objects.create(
            course=self.course,
            student=self.student.student_profile,
            grade=95,
            status="completed",
        )
        # student2 must be untouched
        assert fresh_gpa(student2) == Decimal("0.00")
        # student1 must be updated
        assert fresh_gpa(self.student) == Decimal("4.00")
