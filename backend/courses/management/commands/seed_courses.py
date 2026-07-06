import datetime
from django.core.management.base import BaseCommand
from courses.models import (
    Course, CourseFaculty, Enrollment, Timetable,
    Curriculum, CurriculumLevel, CourseSlot
)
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
    help = "Seed database with courses, curriculums, course slots, enrollments, and timetables"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dev",
            action="store_true",
            help="Seed additional dev/test data",
        )

    def handle(self, *args, **options):
        is_dev = options.get("dev", False)
        if is_dev:
            self.seed_courses()
            self.seed_curricula()
            self.seed_course_faculty()
            self.seed_enrollments()
            self.seed_timetables()
        else:
            self.stdout.write(self.style.WARNING("No data to seed without --dev flag for courses."))

    # ------------------------------------------------------------------

    def seed_courses(self):
        admin_user = User.objects.filter(college_id="su").first()
        for cdata in COURSES:
            course, created = Course.objects.update_or_create(
                course_code=cdata["course_code"],
                defaults={
                    "course_name": cdata["course_name"],
                    "description": cdata["description"],
                    "credit_hours": cdata["credit_hours"],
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

    def seed_curricula(self):
        self.stdout.write(self.style.MIGRATE_HEADING("  Seeding Curricula, Levels, and CourseSlots..."))

        # Get departments
        cs_dept = Department.objects.filter(code="03").first()
        math_dept = Department.objects.filter(code="04").first()

        if not cs_dept or not math_dept:
            self.stdout.write(self.style.ERROR("    CS or Math department missing."))
            return

        # 1. Seed Curricula
        cs_curriculum, _ = Curriculum.objects.update_or_create(
            department=cs_dept,
            catalog_year=2022,
            defaults={
                "name": "Computer Science Curriculum 2022",
                "graduation_min_credits": 120,
                "max_credits_per_semester": 18,
                "max_credits_per_summer": 9,
                "is_active": True,
            }
        )

        math_curriculum, _ = Curriculum.objects.update_or_create(
            department=math_dept,
            catalog_year=2022,
            defaults={
                "name": "Mathematics Curriculum 2022",
                "graduation_min_credits": 120,
                "max_credits_per_semester": 18,
                "max_credits_per_summer": 9,
                "is_active": True,
            }
        )

        # 2. Seed Levels
        cs_levels = {}
        for lvl in range(1, 5):
            level, _ = CurriculumLevel.objects.update_or_create(
                curriculum=cs_curriculum,
                level_number=lvl,
                defaults={"min_credits": (lvl - 1) * 30}
            )
            cs_levels[lvl] = level

        math_levels = {}
        for lvl in range(1, 5):
            level, _ = CurriculumLevel.objects.update_or_create(
                curriculum=math_curriculum,
                level_number=lvl,
                defaults={"min_credits": (lvl - 1) * 30}
            )
            math_levels[lvl] = level

        # 3. Seed CourseSlots
        # CS Curriculum slots
        slots_to_seed = [
            # Level 1 Semester 1
            {"level": 1, "semester": "1", "type": "REQUIRED", "code": "cs101"},
            {"level": 1, "semester": "1", "type": "REQUIRED", "code": "math101"},
            # Level 1 Semester 2
            {"level": 1, "semester": "2", "type": "REQUIRED", "code": "cs201"},
            # Specific Elective slot (completed by student, has course set to avoid NoneType gpa error)
            {"level": 1, "semester": "2", "type": "ELECTIVE", "code": "math201"},
            # Empty/Template Elective slot (to show eligible courses, course is None)
            {"level": 1, "semester": "2", "type": "ELECTIVE", "code": None, "electives": ["cs401"]},
            # Level 2 Semester 1
            {"level": 2, "semester": "1", "type": "REQUIRED", "code": "cs301"},
            # Level 2 Semester 2
            {"level": 2, "semester": "2", "type": "REQUIRED", "code": "cs401"},
        ]

        for slot_data in slots_to_seed:
            course = Course.objects.filter(course_code=slot_data["code"]).first() if slot_data["code"] else None

            # CourseSlot is unique-together with curriculum_level, type, course, semester.
            slot, created = CourseSlot.objects.update_or_create(
                curriculum_level=cs_levels[slot_data["level"]],
                type=slot_data["type"],
                course=course,
                semester=slot_data["semester"],
                defaults={"is_active": True}
            )

            if slot_data.get("electives"):
                for el_code in slot_data["electives"]:
                    el_course = Course.objects.filter(course_code=el_code).first()
                    if el_course:
                        slot.eligible_courses.add(el_course)

        # Math Curriculum slots
        math_slots = [
            {"level": 1, "semester": "1", "type": "REQUIRED", "code": "math101"},
            {"level": 1, "semester": "2", "type": "REQUIRED", "code": "math201"},
        ]
        for slot_data in math_slots:
            course = Course.objects.filter(course_code=slot_data["code"]).first()
            CourseSlot.objects.update_or_create(
                curriculum_level=math_levels[slot_data["level"]],
                type=slot_data["type"],
                course=course,
                semester=slot_data["semester"],
                defaults={"is_active": True}
            )

        # 4. Assign curricula to students
        for student_profile in StudentProfile.objects.all():
            if student_profile.user.department_id == "03":
                student_profile.curriculum = cs_curriculum
            elif student_profile.user.department_id == "04":
                student_profile.curriculum = math_curriculum
            student_profile.save(update_fields=["curriculum"])
            self.stdout.write(self.style.SUCCESS(f"    Assigned curriculum to student {student_profile.user.college_id}"))

    def seed_course_faculty(self):
        """Assign dr001 as faculty for CS courses, dr002 for CS courses as well, under proper semesters."""
        lecturers = FacultyProfile.objects.filter(user__college_id__in=["dr001", "dr002"])
        lecturer_map = {fp.user.college_id: fp for fp in lecturers}

        for course in Course.objects.filter(course_code__in=[c["course_code"] for c in COURSES]):
            sem = "1" if course.course_code in ["cs101", "math101", "cs301"] else "2"

            primary = lecturer_map.get("dr001")
            if primary:
                CourseFaculty.objects.update_or_create(
                    course=course,
                    faculty=primary,
                    academic_year="2025/2026",
                    semester=sem,
                    defaults={"is_active": True},
                )

            secondary = lecturer_map.get("dr002")
            if secondary and course.course_code in ["cs101", "cs201"]:
                CourseFaculty.objects.update_or_create(
                    course=course,
                    faculty=secondary,
                    academic_year="2025/2026",
                    semester=sem,
                    defaults={"is_active": True},
                )
        self.stdout.write(self.style.SUCCESS("  CourseFaculty assignments seeded."))

    def seed_enrollments(self):
        students = StudentProfile.objects.all()
        courses = Course.objects.filter(course_code__in=[c["course_code"] for c in COURSES])
        if not students.exists():
            self.stdout.write(self.style.WARNING("  No students found — skipping enrollments."))
            return

        for student in students:
            curriculum = student.curriculum
            if not curriculum:
                continue

            for course in courses:
                # Find course slot in student's curriculum
                slot = CourseSlot.objects.filter(
                    curriculum_level__curriculum=curriculum,
                    course=course
                ).first()

                # If not found directly, check if the course is in eligible_courses for any elective slot
                if not slot:
                    slot = CourseSlot.objects.filter(
                        curriculum_level__curriculum=curriculum,
                        eligible_courses=course
                    ).first()

                if not slot:
                    # Course not part of student's curriculum, skip enrollment
                    continue

                # Determine status and grade based on course code
                if course.course_code in ["cs101", "math101"]:
                    status, grade = "completed", 88
                elif course.course_code in ["cs201", "math201"]:
                    status, grade = "completed", 92
                else:
                    status, grade = "active", None

                # Create or update enrollment
                Enrollment.objects.update_or_create(
                    student=student,
                    course_slot=slot,
                    defaults={
                        "status": status,
                        "grade": grade,
                        "academic_year": "2025/2026"
                    },
                )

            # Recalculate GPA for the student after completing enrollments
            student.refresh_gpa()

        self.stdout.write(self.style.SUCCESS(
            f"  Enrolled students in their respective curriculum slots and updated GPAs."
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
