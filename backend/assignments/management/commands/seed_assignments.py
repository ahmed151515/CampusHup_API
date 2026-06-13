import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from assignments.models import Assignment
from courses.models import Course
from accounts.models import FacultyProfile, StudentProfile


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
        "due_days": 10,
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
    help = "Seed assignments app with mock assignments"

    def handle(self, *args, **options):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(self.style.ERROR(
                "Faculty dr001 not found. Run seed --dev first."
            ))
            return

        for adata in ASSIGNMENT_DATA:
            course = Course.objects.filter(course_code=adata["course_code"]).first()
            if not course:
                self.stdout.write(self.style.WARNING(
                    f"Course {adata['course_code']} not found — skipping assignment '{adata['title']}'"
                ))
                continue

            due_date = timezone.now() + datetime.timedelta(days=adata["due_days"])
            assignment, created = Assignment.objects.get_or_create(
                title=adata["title"],
                course=course,
                defaults={
                    "created_by": faculty,
                    "description": adata["description"],
                    "due_date": due_date,
                    "max_grade": adata["max_grade"],
                },
            )
            status = "Created" if created else "Already exists"
            self.stdout.write(self.style.SUCCESS(
                f"  {status}: Assignment '{assignment.title}' ({course.course_code})"
            ))
