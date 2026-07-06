from django.test import TestCase
from rest_framework.test import APIClient
from accounts.tests import make_department, make_student, make_faculty
from courses.models import Course, Enrollment, Curriculum, CurriculumLevel, CourseSlot
from courses.serializers import CourseSlotSerializer, EnrollmentSerializer
from assignments.models import Assignment, Submission
from assignments.serializers import SubmissionSerializer
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
import datetime

class NavigationDisplayTests(TestCase):
    def setUp(self):
        self.dept = make_department(code="03", name="cs")
        self.student_user = make_student("202603001")
        self.student = self.student_user.student_profile
        self.faculty_user = make_faculty("DR001")
        self.faculty = self.faculty_user.faculty_profile
        
        self.course = Course.objects.create(
            course_code="cs101",
            course_name="Introduction to CS",
            credit_hours=3,
        )
        
        self.curriculum = Curriculum.objects.create(
            department=self.dept,
            name="Computer Science Curriculum",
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

    def test_course_slot_serializer_includes_course_name(self):
        serializer = CourseSlotSerializer(self.slot)
        self.assertEqual(serializer.data["course"], "cs101")
        self.assertEqual(serializer.data["course_name"], "Introduction to CS")

    def test_enrollment_serializer_includes_course_name_and_code(self):
        enrollment = Enrollment.objects.create(
            student=self.student,
            course_slot=self.slot,
            academic_year="2025/2026",
            status="active"
        )
        serializer = EnrollmentSerializer(enrollment)
        self.assertEqual(serializer.data["course_slot"], self.slot.id)
        self.assertEqual(serializer.data["course_name"], "Introduction to CS")
        self.assertEqual(serializer.data["course_code"], "cs101")

    def test_curriculum_study_plan_includes_course_name_and_status(self):
        # Assign curriculum to student
        self.student.curriculum = self.curriculum
        self.student.save()

        # Enroll student in the slot
        Enrollment.objects.create(
            student=self.student,
            course_slot=self.slot,
            academic_year="2025/2026",
            status="completed"
        )

        study_plan = self.student.curriculum_study_plan()
        self.assertEqual(study_plan["curriculum"], "Computer Science Curriculum")
        self.assertEqual(study_plan["curriculum_name"], "Computer Science Curriculum")
        
        levels = study_plan["levels"]
        self.assertEqual(len(levels), 1)
        self.assertEqual(levels[0]["level"], 1)
        
        slots = levels[0]["slots"]
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["id"], self.slot.id)
        self.assertEqual(slots[0]["course_code"], "cs101")
        self.assertEqual(slots[0]["course_name"], "Introduction to CS")
        self.assertEqual(slots[0]["status"], "completed")

    def test_submission_serializer_includes_student_name(self):
        assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.faculty,
            title="Assignment 1",
            description="Test description",
            due_date=timezone.now() + datetime.timedelta(days=1),
            max_grade=10.0,
        )
        submission = Submission.objects.create(
            assignment=assignment,
            student=self.student,
            file=SimpleUploadedFile("sub.txt", b"my content"),
        )
        serializer = SubmissionSerializer(submission)
        self.assertEqual(serializer.data["student"], "202603001")
        
        # Get expected name
        full_name = self.student.user.get_full_name()
        self.assertEqual(serializer.data["student_name"], full_name)
