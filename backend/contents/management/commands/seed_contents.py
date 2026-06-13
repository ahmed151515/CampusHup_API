from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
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

        # Check if already seeded
        try:
            mock_pdf = ContentFile(b"%PDF-1.4 mock content", name="intro_to_python.pdf")

            material, created = Material.objects.update_or_create(
                course=course,
                title="Introduction to Python PDF",
                defaults={
                    "uploaded_by": faculty,
                    "file": mock_pdf,
                }
            )

            if created:
                self.stdout.write(self.style.SUCCESS(f"  Material created: {material.title} for {course.course_code}"))
            else:
                self.stdout.write(self.style.SUCCESS(f"  Material updated: {material.title} for {course.course_code}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"  Failed to create material: {e}"))
