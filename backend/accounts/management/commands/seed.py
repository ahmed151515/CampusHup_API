from django.core.management.base import BaseCommand
from django.core.management import call_command
from accounts.models import Department, User


# ---------------------------------------------------------------------------
# Mock data definitions
# ---------------------------------------------------------------------------

DEPARTMENTS = [
    {
        "name": "Staff Administration",
        "code": "05",
        "description": "Administrative staff",
    },
    {
        "name": "Computer Science",
        "code": "03",
        "description": "Computer Science Department",
    },
    {"name": "Mathematics", "code": "04", "description": "Mathematics Department"},
    {"name": "Engineering", "code": "02", "description": "Engineering Department"},
]

STUDENTS = [
    {
        "college_id": "2022030001",
        "first_name": "Ahmed",
        "last_name": "Hassan",
        "email": "ahmed.hassan@student.edu",
        "student_profile": {"join_date_year": 2022},
        "department_id": "03",
    },
    {
        "college_id": "2022030002",
        "first_name": "Sara",
        "last_name": "Mohamed",
        "email": "sara.mohamed@student.edu",
        "student_profile": {"join_date_year": 2022},
        "department_id": "03",
    },
    {
        "college_id": "2023030001",
        "first_name": "Omar",
        "last_name": "Ali",
        "email": "omar.ali@student.edu",
        "student_profile": {"join_date_year": 2023},
        "department_id": "03",
    },
    {
        "college_id": "2023030002",
        "first_name": "Nour",
        "last_name": "Ibrahim",
        "email": "nour.ibrahim@student.edu",
        "student_profile": {"join_date_year": 2023},
        "department_id": "03",
    },
    {
        "college_id": "2022040001",
        "first_name": "Youssef",
        "last_name": "Khalil",
        "email": "youssef.khalil@student.edu",
        "student_profile": {"join_date_year": 2022},
        "department_id": "04",
    },
]

FACULTY = [
    {
        "college_id": "dr001",
        "first_name": "Dr. Amr",
        "last_name": "Salah",
        "email": "dr.amr@faculty.edu",
        "department_id": "03",
        "faculty_profile": {},
    },
    {
        "college_id": "dr002",
        "first_name": "Dr. Heba",
        "last_name": "Mahmoud",
        "email": "dr.heba@faculty.edu",
        "department_id": "03",
        "faculty_profile": {},
    },
    {
        "college_id": "dr003",
        "first_name": "Dr. Khaled",
        "last_name": "Nasser",
        "email": "dr.khaled@faculty.edu",
        "department_id": "04",
        "faculty_profile": {},
    },
]


class Command(BaseCommand):
    help = "Seed database with init data and mock data across all apps"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dev",
            action="store_true",
            help="Seed full dev/test data for all apps",
        )

    def handle(self, *args, **options):
        is_dev = options.get("dev", False)

        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Seeding Accounts ==="))
        self.seed_departments(is_dev=is_dev)
        self.seed_admin()
        if is_dev:
            self.seed_students()
            self.seed_faculty()

        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Seeding Courses ==="))
        call_command("seed_courses", dev=is_dev)

        if is_dev:
            self.stdout.write(self.style.MIGRATE_HEADING("\n=== Seeding Quizzes ==="))
            call_command("seed_quiz")

            self.stdout.write(
                self.style.MIGRATE_HEADING("\n=== Seeding Assignments ===")
            )
            call_command("seed_assignments")

            self.stdout.write(
                self.style.MIGRATE_HEADING("\n=== Seeding Attendance ===")
            )
            call_command("seed_attendances")

            self.stdout.write(
                self.style.MIGRATE_HEADING("\n=== Seeding Chat / Communication ===")
            )
            call_command("seed_communication")

            self.stdout.write(self.style.MIGRATE_HEADING("\n=== Seeding Contents ==="))
            call_command("seed_contents")

        self.stdout.write(
            self.style.SUCCESS("\n[DONE] All seed operations completed successfully!\n")
        )

    # ------------------------------------------------------------------
    # Seeder methods
    # ------------------------------------------------------------------

    def seed_students(self):
        for data in STUDENTS:
            try:
                data = dict(data)  # shallow copy so pop does not mutate constant
                User.objects.create_student(data)
                self.stdout.write(
                    self.style.SUCCESS(f"  Student created: {data.get('college_id')}")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f"  Student skip ({data.get('college_id')}): {e}"
                    )
                )

    def seed_faculty(self):
        for data in FACULTY:
            try:
                data = dict(data)
                User.objects.create_faculty(data)
                self.stdout.write(
                    self.style.SUCCESS(f"  Faculty created: {data.get('college_id')}")
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f"  Faculty skip ({data.get('college_id')}): {e}"
                    )
                )

    def seed_admin(self):
        data = {
            "college_id": "su",
            "password": "su",
            "first_name": "Super",
            "last_name": "Admin",
            "email": "su@admin.com",
        }
        try:
            User.objects.create_superuser(**data)
            self.stdout.write(
                self.style.SUCCESS(f"  Admin created: {data['college_id']}")
            )
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"  Admin skip: {e}"))

    def seed_departments(self, is_dev: bool):
        dept_list = (
            DEPARTMENTS if is_dev else [DEPARTMENTS[0]]
        )  # always seed staff dept
        for d in dept_list:
            try:
                dept = Department(**d)
                dept.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  Department created: {d['code']} — {d['name']}"
                    )
                )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(f"  Department skip ({d['code']}): {e}")
                )
