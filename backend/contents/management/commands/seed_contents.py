from django.core.management.base import BaseCommand
from common.seed_helpers import generate_pdf_file
from contents.models import Material
from courses.models import Course
from accounts.models import FacultyProfile

class Command(BaseCommand):
    help = "Seed contents app with mock materials"

    def handle(self, *args, **options):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(self.style.ERROR("Faculty dr001 not found. Run seed --dev first."))
            return

        course = Course.objects.filter(course_code="cs101").first()
        if not course:
            self.stdout.write(self.style.ERROR("Course cs101 not found."))
            return

        try:
            # Generate a real PDF file with ReportLab containing actual text
            pdf_content = (
                "Python Programming Introduction\n\n"
                "Python is an interpreted, high-level, general-purpose programming language.\n"
                "Created by Guido van Rossum and first released in 1991, Python's design philosophy\n"
                "emphasizes code readability with its notable use of significant whitespace.\n\n"
                "Key Topics in this Lecture:\n"
                "1. Variables and Data Types: Integers, Floats, Strings, and Booleans.\n"
                "2. Control Flow: if, elif, else statements for decision making.\n"
                "3. Loops: for loops and while loops for iterative execution.\n"
                "4. Functions: defining reusable code blocks using the 'def' keyword.\n"
                "5. Lists: ordered, mutable sequences of elements.\n\n"
                "Please review this material carefully in preparation for Python Basics Quiz."
            )
            real_pdf = generate_pdf_file("intro_to_python.pdf", pdf_content)

            material, created = Material.objects.update_or_create(
                course=course,
                title="Introduction to Python PDF",
                defaults={
                    "uploaded_by": faculty,
                    "file": real_pdf,
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"  Material created: {material.title} for {course.course_code}"))
            else:
                self.stdout.write(self.style.SUCCESS(f"  Material updated: {material.title} for {course.course_code}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"  Failed to create material: {e}"))
