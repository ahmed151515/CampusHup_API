from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from accounts.models import Department
from accounts.tests import make_department, make_faculty, make_student
from courses.models import Course, CourseFaculty, Enrollment, Curriculum, CurriculumLevel, CourseSlot
from assignments.models import Assignment, Submission
from django.utils import timezone
import datetime
from django.core.files.uploadedfile import SimpleUploadedFile


class AssignmentsDataLeakageTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.department = make_department(code="CS", name="Computer Science")

        # Course 1 setup
        self.course1 = Course.objects.create(
            course_code="CS101",
            course_name="Intro to CS",
            credit_hours=3,
        )
        self.faculty1_user = make_faculty("F1")
        self.faculty1 = self.faculty1_user.faculty_profile
        CourseFaculty.objects.create(
            course=self.course1,
            faculty=self.faculty1,
            academic_year="2025/2026",
            semester="1",
        )

        # Course 2 setup
        self.course2 = Course.objects.create(
            course_code="CS102",
            course_name="Data Structures",
            credit_hours=3,
        )
        self.faculty2_user = make_faculty("F2")
        self.faculty2 = self.faculty2_user.faculty_profile
        CourseFaculty.objects.create(
            course=self.course2,
            faculty=self.faculty2,
            academic_year="2025/2026",
            semester="1",
        )

        # Shared Curriculum Setup
        self.curriculum = Curriculum.objects.create(
            department=self.department,
            name="Test Curriculum",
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
        self.slot1 = CourseSlot.objects.create(
            curriculum_level=self.level,
            type="REQUIRED",
            course=self.course1,
            semester="1",
        )

        # Assignment in Course 1
        self.assignment1 = Assignment.objects.create(
            course=self.course1,
            created_by=self.faculty1,
            title="Assignment 1",
            description="Test assignment",
            due_date=timezone.now() + datetime.timedelta(days=10),
            max_grade=10.0,
        )

        # Student enrolled in Course 1
        self.student_user = make_student("S1")
        self.student = self.student_user.student_profile
        Enrollment.objects.create(
            course_slot=self.slot1,
            student=self.student,
            academic_year="2025/2026",
        )

        # Submission
        self.submission = Submission.objects.create(
            assignment=self.assignment1,
            student=self.student,
            file=SimpleUploadedFile(
                "dummy.pdf", b"fake-content", content_type="application/pdf"
            ),
        )

        self.list_url = reverse(
            "v1:submission-list",
            kwargs={
                "course_code": self.course1.course_code,
                "assignment_pk": self.assignment1.pk,
            },
        )

    def test_assigned_faculty_can_list_course_submissions(self):
        self.client.force_authenticate(user=self.faculty1_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

    def test_unassigned_faculty_cannot_list_course_submissions_returns_403(self):
        self.client.force_authenticate(user=self.faculty2_user)
        res = self.client.get(self.list_url)
        self.assertEqual(res.status_code, 403)

    def test_enrolled_student_can_list_course_assignments(self):
        url = reverse("v1:assignment-list", kwargs={"course_code": self.course1.course_code})
        self.client.force_authenticate(user=self.student_user)
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data), 1)

    def test_unenrolled_student_cannot_list_course_assignments_returns_403(self):
        other_student = make_student("S_UNENROLLED")
        url = reverse("v1:assignment-list", kwargs={"course_code": self.course1.course_code})
        self.client.force_authenticate(user=other_student)
        res = self.client.get(url)
        self.assertEqual(res.status_code, 403)

    def test_enrolled_student_can_submit_new_assignment(self):
        new_assignment = Assignment.objects.create(
            course=self.course1,
            created_by=self.faculty1,
            title="Assignment 2",
            description="Submit test",
            due_date=timezone.now() + datetime.timedelta(days=5),
            max_grade=20.0,
        )
        submit_url = reverse(
            "v1:submission-list",
            kwargs={
                "course_code": self.course1.course_code,
                "assignment_pk": new_assignment.pk,
            },
        )
        self.client.force_authenticate(user=self.student_user)
        res = self.client.post(
            submit_url,
            {
                "file": SimpleUploadedFile(
                    "answer.pdf", b"%PDF-1.4 sample", content_type="application/pdf"
                )
            },
            format="multipart",
        )
        self.assertEqual(res.status_code, 201)

    def test_unenrolled_student_cannot_submit_assignment_returns_403(self):
        other_student = make_student("S_OUTSIDER")
        self.client.force_authenticate(user=other_student)
        res = self.client.post(
            self.list_url,
            {
                "file": SimpleUploadedFile(
                    "answer.pdf", b"%PDF-1.4 sample", content_type="application/pdf"
                )
            },
            format="multipart",
        )
        self.assertEqual(res.status_code, 403)


class SubmissionModelTests(TestCase):
    def setUp(self):
        self.department = make_department(code="CS2", name="Computer Science 2")
        self.course = Course.objects.create(
            course_code="CS201",
            course_name="Advanced CS",
            credit_hours=3,
        )
        self.faculty_user = make_faculty("F3")

        # Shared Curriculum Setup
        self.curriculum = Curriculum.objects.create(
            department=self.department,
            name="Test Curriculum 2",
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

        self.assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.faculty_user.faculty_profile,
            title="Assignment 2",
            description="Test",
            due_date=timezone.now() + datetime.timedelta(days=1),
            max_grade=100.0,
        )
        self.student_user = make_student("S2")
        self.student = self.student_user.student_profile
        Enrollment.objects.create(
            course_slot=self.slot,
            student=self.student,
            academic_year="2025/2026",
        )

    def test_submission_after_due_date_is_marked_late(self):
        self.assignment.due_date = timezone.now() - datetime.timedelta(days=1)
        self.assignment.save()

        submission = Submission.objects.create(
            assignment=self.assignment,
            student=self.student,
            file=SimpleUploadedFile(
                "late.pdf", b"data", content_type="application/pdf"
            ),
        )
        self.assertEqual(submission.status, Submission.STATUS_LATE)

    def test_graded_at_set_on_first_grade(self):
        submission = Submission.objects.create(
            assignment=self.assignment,
            student=self.student,
            file=SimpleUploadedFile(
                "test.pdf", b"data", content_type="application/pdf"
            ),
        )
        self.assertEqual(submission.status, Submission.STATUS_PENDING)
        self.assertIsNone(submission.graded_at)

        submission.grade = 90.0
        submission.save()
        self.assertEqual(submission.status, Submission.STATUS_GRADED)
        self.assertIsNotNone(submission.graded_at)

    def test_grade_exceeding_max_grade_raises_validation_error(self):
        from django.core.exceptions import ValidationError

        submission = Submission.objects.create(
            assignment=self.assignment,
            student=self.student,
            file=SimpleUploadedFile(
                "test.pdf", b"data", content_type="application/pdf"
            ),
        )
        submission.grade = 105.0
        with self.assertRaises(ValidationError) as context:
            submission.save()

        self.assertIn("exceeds the maximum allowed grade", str(context.exception))
