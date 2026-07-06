import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from assignments.models import Assignment, Submission
from courses.models import Course, Enrollment
from accounts.models import FacultyProfile, StudentProfile
from common.seed_helpers import generate_pdf_file
from decimal import Decimal


ASSIGNMENT_DATA = [
    {
        "course_code": "cs101",
        "title": "Hello World Program",
        "description": "Write a Python program that prints 'Hello, World!' and then prompts the user for their name and greets them.",
        "due_days": 7,
        "max_grade": 10.00,
    },
    {
        "course_code": "cs101",
        "title": "FizzBuzz Implementation",
        "description": "Implement the classic FizzBuzz problem for numbers 1 through 100. Print 'Fizz' for multiples of 3, 'Buzz' for multiples of 5, and 'FizzBuzz' for both.",
        "due_days": 14,
        "max_grade": 20.00,
    },
    {
        "course_code": "cs201",
        "title": "Linked List Implementation",
        "description": "Implement a singly linked list in Python with methods for append, prepend, delete, and search. Include unit tests.",
        "due_days": -2,  # Past assignment to test late submissions
        "max_grade": 30.00,
    },
    {
        "course_code": "cs201",
        "title": "Binary Search Tree",
        "description": "Implement a BST with insert, search, and in-order traversal. Demonstrate with at least 10 sample insertions.",
        "due_days": 21,
        "max_grade": 40.00,
    },
    {
        "course_code": "math101",
        "title": "Derivatives Problem Set",
        "description": "Solve the 20 derivative problems on the attached sheet. Show all working steps clearly.",
        "due_days": 5,
        "max_grade": 25.00,
    },
    {
        "course_code": "math101",
        "title": "Integration Worksheet",
        "description": "Complete the integration worksheet covering definite and indefinite integrals. Explain each method used.",
        "due_days": 12,
        "max_grade": 25.00,
    },
]


class Command(BaseCommand):
    help = "Seed assignments app with mock assignments and student submissions"

    def handle(self, *args, **options):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(self.style.ERROR(
                "Faculty dr001 not found. Run seed --dev first."
            ))
            return

        seeded_assignments = []
        for adata in ASSIGNMENT_DATA:
            course = Course.objects.filter(course_code=adata["course_code"]).first()
            if not course:
                self.stdout.write(self.style.WARNING(
                    f"Course {adata['course_code']} not found — skipping assignment '{adata['title']}'"
                ))
                continue

            due_date = timezone.now() + datetime.timedelta(days=adata["due_days"])
            
            # Generate a real PDF file with ReportLab for assignment instructions
            pdf_content = (
                f"Course Code: {course.course_code.upper()}\n"
                f"Assignment Title: {adata['title']}\n"
                f"Maximum Grade: {adata['max_grade']} points\n"
                f"Due Date: {due_date.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                f"Description:\n{adata['description']}\n\n"
                f"Instructions:\n"
                f"1. Submit your solutions in PDF format.\n"
                f"2. Show all your code, design diagrams, or mathematical proofs.\n"
                f"3. Make sure to comment your work."
            )
            filename = f"instructions_{course.course_code}_{adata['title'].replace(' ', '_').lower()}.pdf"
            pdf_file = generate_pdf_file(filename, pdf_content)

            assignment, created = Assignment.objects.get_or_create(
                title=adata["title"],
                course=course,
                defaults={
                    "created_by": faculty,
                    "description": adata["description"],
                    "due_date": due_date,
                    "max_grade": adata["max_grade"],
                    "file": pdf_file,
                },
            )
            seeded_assignments.append(assignment)
            status = "Created" if created else "Already exists"
            self.stdout.write(self.style.SUCCESS(
                f"  {status}: Assignment '{assignment.title}' ({course.course_code})"
            ))

        # --- Seed Submissions ---
        students = StudentProfile.objects.all()
        if not students.exists():
            self.stdout.write(self.style.WARNING("  No students found — skipping submissions."))
            return

        self.stdout.write(self.style.MIGRATE_HEADING("  Seeding Student Assignment Submissions..."))
        
        for assignment in seeded_assignments:
            # We will seed submissions for students enrolled in the assignment's course
            # To get enrolled students, we query student profiles with active or completed enrollment in the course_slot
            enrollments = Enrollment.objects.filter(
                course_slot__course=assignment.course,
                status__in=["active", "completed"]
            ).select_related("student")
            
            for index, enrollment in enumerate(enrollments):
                student = enrollment.student
                college_id = student.user.college_id

                # Match all cases of submissions:
                # - Index 0: Graded submission (On-time)
                # - Index 1: Pending submission (Needs grading)
                # - Index 2: Late submission
                # - Index 3+: No submission (Skip)
                
                if index == 0:
                    # Graded Submission
                    submit_time = assignment.due_date - datetime.timedelta(days=2)
                    pdf_text = (
                        f"Student Solution: {student.user.first_name} {student.user.last_name} ({college_id})\n"
                        f"Assignment: {assignment.title}\n\n"
                        f"Solution Details:\n"
                        f"Here is my solution code and explanation for {assignment.title}.\n"
                        f"I have successfully implemented all criteria and passed the local tests."
                    )
                    sub_file = generate_pdf_file(f"sol_{college_id}_{assignment.id}.pdf", pdf_text)
                    
                    submission, created = Submission.objects.get_or_create(
                        assignment=assignment,
                        student=student,
                        defaults={
                            "file": sub_file,
                            "grade": Decimal(str(round(float(assignment.max_grade) * 0.9, 2))),
                            "feedback": "Excellent work! Well documented and all tests pass.",
                            "status": "graded",
                            "graded_at": timezone.now(),
                        }
                    )
                    # Force backdating submitted_at (since auto_now_add doesn't let us set it on create)
                    Submission.objects.filter(id=submission.id).update(submitted_at=submit_time)
                    
                elif index == 1:
                    # Pending Submission
                    submit_time = assignment.due_date - datetime.timedelta(days=1)
                    pdf_text = (
                        f"Student Solution: {student.user.first_name} {student.user.last_name} ({college_id})\n"
                        f"Assignment: {assignment.title}\n\n"
                        f"Draft submission for review."
                    )
                    sub_file = generate_pdf_file(f"sol_{college_id}_{assignment.id}.pdf", pdf_text)
                    
                    submission, created = Submission.objects.get_or_create(
                        assignment=assignment,
                        student=student,
                        defaults={
                            "file": sub_file,
                            "grade": None,
                            "feedback": "",
                            "status": "pending",
                        }
                    )
                    Submission.objects.filter(id=submission.id).update(submitted_at=submit_time)
                    
                elif index == 2:
                    # Late Submission
                    submit_time = assignment.due_date + datetime.timedelta(days=1)
                    pdf_text = (
                        f"Student Solution: {student.user.first_name} {student.user.last_name} ({college_id})\n"
                        f"Assignment: {assignment.title}\n\n"
                        f"Apologies for the delay, here is my completed assignment submission."
                    )
                    sub_file = generate_pdf_file(f"sol_{college_id}_{assignment.id}.pdf", pdf_text)
                    
                    submission, created = Submission.objects.get_or_create(
                        assignment=assignment,
                        student=student,
                        defaults={
                            "file": sub_file,
                            "grade": Decimal(str(round(float(assignment.max_grade) * 0.7, 2))),
                            "feedback": "Good answer but marked late due to late submission.",
                            "status": "late",
                            "graded_at": timezone.now(),
                        }
                    )
                    Submission.objects.filter(id=submission.id).update(submitted_at=submit_time)
                    
                else:
                    # No submission (skip)
                    continue

                self.stdout.write(self.style.SUCCESS(
                    f"    Submission created: {college_id} -> '{assignment.title}' ({submission.status})"
                ))
