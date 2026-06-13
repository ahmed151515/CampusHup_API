import datetime
from django.core.management.base import BaseCommand
from courses.models import Course, CourseFaculty, Enrollment, Timetable
from accounts.models import Department, User, StudentProfile, FacultyProfile


# ---------------------------------------------------------------------------
# Mock data
# ---------------------------------------------------------------------------

COURSES = [
    {
        "course_code": "cs101",
        "course_name": "Introduction to Computer Science",
        "description": "Fundamental concepts of programming, algorithms, and computational thinking.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 1,
        "prerequisites": [],
    },
    {
        "course_code": "cs201",
        "course_name": "Data Structures and Algorithms",
        "description": "Arrays, linked lists, trees, graphs, sorting, and searching algorithms.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 2,
        "prerequisites": ["cs101"],
    },
    {
        "course_code": "cs301",
        "course_name": "Operating Systems",
        "description": "Process management, memory, file systems, and concurrency.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 3,
        "prerequisites": ["cs201"],
    },
    {
        "course_code": "math101",
        "course_name": "Calculus I",
        "description": "Limits, derivatives, integrals, and their applications.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 1,
        "prerequisites": [],
    },
    {
        "course_code": "math201",
        "course_name": "Linear Algebra",
        "description": "Vectors, matrices, linear transformations, eigenvalues and eigenvectors.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 2,
        "prerequisites": ["math101"],
    },
    {
        "course_code": "cs401",
        "course_name": "Database Systems",
        "description": "Relational model, SQL, normalization, transactions, and indexing.",
        "credit_hours": 3,
        "department_code": "03",
        "semester": 4,
        "prerequisites": ["cs201"],
    },
]

TIMETABLE_ENTRIES = [
    {"course_code": "cs101",  "day": "Mon", "start": (9,  0), "end": (11, 0), "room": "Hall A"},
    {"course_code": "cs101",  "day": "Tue", "start": (9,  0), "end": (10, 0), "room": "Lab 1"},
    {"course_code": "cs201",  "day": "Mon", "start": (11, 0), "end": (13, 0), "room": "Hall B"},
    {"course_code": "cs201",  "day": "Wed", "start": (11, 0), "end": (12, 0), "room": "Lab 2"},
    {"course_code": "cs301",  "day": "Tue", "start": (13, 0), "end": (15, 0), "room": "Hall C"},
    {"course_code": "math101","day": "Mon", "start": (9,  0), "end": (11, 0), "room": "Hall D"},
    {"course_code": "math201","day": "Thu", "start": (9,  0), "end": (11, 0), "room": "Hall B"},
    {"course_code": "cs401",  "day": "Wed", "start": (13, 0), "end": (15, 0), "room": "Hall A"},
]


class Command(BaseCommand):
    help = "Seed database with courses, enrollments, and timetables"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dev",
            action="store_true",
            help="Seed additional dev/test data (courses, enrollments, timetables)",
        )

    def handle(self, *args, **options):
        is_dev = options.get("dev", False)
        if is_dev:
            self.seed_courses()
            self.seed_course_faculty()
            self.seed_enrollments()
            self.seed_timetables()
        else:
            self.stdout.write(self.style.WARNING("No data to seed without --dev flag for courses."))

    # ------------------------------------------------------------------

    def seed_courses(self):
        admin_user = User.objects.filter(college_id="su").first()
        for cdata in COURSES:
            dept = Department.objects.filter(code=cdata["department_code"]).first()
            if not dept:
                self.stdout.write(self.style.ERROR(
                    f"Department {cdata['department_code']} not found. Run seed --dev first."
                ))
                continue
            course, created = Course.objects.update_or_create(
                course_code=cdata["course_code"],
                defaults={
                    "course_name": cdata["course_name"],
                    "description": cdata["description"],
                    "credit_hours": cdata["credit_hours"],
                    "department": dept,
                    "semester": cdata["semester"],
                    "is_active": True,
                    "created_by": admin_user,
                },
            )
            label = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(
                f"  {label}: Course {course.course_code} — {course.course_name}"
            ))

        # Seed prerequisites
        for cdata in COURSES:
            course = Course.objects.filter(course_code=cdata["course_code"]).first()
            if course and cdata.get("prerequisites"):
                for prereq_code in cdata["prerequisites"]:
                    prereq = Course.objects.filter(course_code=prereq_code).first()
                    if prereq:
                        course.prerequisites.add(prereq)
                self.stdout.write(self.style.SUCCESS(f"  Added prerequisites for {course.course_code}"))

    def seed_course_faculty(self):
        """Assign dr001 as lecturer for all seeded courses, dr002 as assistant where available."""
        lecturers = FacultyProfile.objects.filter(user__college_id__in=["dr001", "dr002"])
        lecturer_map = {fp.user.college_id: fp for fp in lecturers}

        for course in Course.objects.filter(course_code__in=[c["course_code"] for c in COURSES]):
            primary = lecturer_map.get("dr001")
            if primary:
                CourseFaculty.objects.update_or_create(
                    course=course, faculty=primary,
                    defaults={"role": "lecturer"},
                )
            secondary = lecturer_map.get("dr002")
            if secondary:
                CourseFaculty.objects.update_or_create(
                    course=course, faculty=secondary,
                    defaults={"role": "assistant"},
                )
        self.stdout.write(self.style.SUCCESS("  CourseFaculty assignments seeded."))

    def seed_enrollments(self):
        students = StudentProfile.objects.all()
        courses = Course.objects.filter(course_code__in=[c["course_code"] for c in COURSES])
        if not students.exists():
            self.stdout.write(self.style.WARNING("  No students found — skipping enrollments."))
            return
        for course in courses:
            for student in students:
                # Seed older courses as completed with numeric grades, new courses as active
                if course.course_code in ["cs101", "math101"]:
                    status, grade = "completed", 88
                elif course.course_code in ["cs201", "math201"]:
                    status, grade = "completed", 92
                else:
                    status, grade = "active", None

                Enrollment.objects.update_or_create(
                    student=student,
                    course=course,
                    defaults={"status": status, "grade": grade},
                )
        self.stdout.write(self.style.SUCCESS(
            f"  Enrolled {students.count()} student(s) in {courses.count()} course(s)."
        ))

    def seed_timetables(self):
        faculty = FacultyProfile.objects.filter(user__college_id="dr001").first()
        if not faculty:
            self.stdout.write(self.style.WARNING("  Faculty dr001 not found — skipping timetables."))
            return
        for entry in TIMETABLE_ENTRIES:
            course = Course.objects.filter(course_code=entry["course_code"]).first()
            if not course:
                continue
            Timetable.objects.update_or_create(
                course=course,
                faculty=faculty,
                day_of_week=entry["day"],
                defaults={
                    "start_time": datetime.time(*entry["start"]),
                    "end_time": datetime.time(*entry["end"]),
                    "room": entry["room"],
                    "semester": "Fall 2026",
                },
            )
        self.stdout.write(self.style.SUCCESS(f"  Seeded {len(TIMETABLE_ENTRIES)} timetable entries."))

    def print_data(self, data, model):
        self.stdout.write(self.style.SUCCESS(f"the data of seed of {model} is \n {data}"))
