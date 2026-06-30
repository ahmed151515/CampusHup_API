import pytest
from django.core.exceptions import ValidationError
from accounts.models import Department, StudentProfile, User
from courses.models import Course, CourseSlot, Curriculum, CurriculumLevel, Enrollment
from courses.services.eligibility import (
    calculate_student_level,
    get_eligible_required_slots,
    get_eligible_elective_slots,
    validate_enrollment_prerequisites,
)

@pytest.fixture
def department():
    return Department.objects.create(code="CS", name="Computer Science")

@pytest.fixture
def admin_user(department):
    return User.objects.create(college_id="ADMIN1", role="admin", department=department)

@pytest.fixture
def curriculum(department):
    return Curriculum.objects.create(
        department=department,
        name="BSc Computer Science",
        catalog_year=2025,
        graduation_min_credits=120,
        max_credits_per_semester=18,
        max_credits_per_summer=6,
    )

@pytest.fixture
def levels(curriculum):
    l1 = CurriculumLevel.objects.create(curriculum=curriculum, level_number=1, min_credits=0)
    l2 = CurriculumLevel.objects.create(curriculum=curriculum, level_number=2, min_credits=30)
    return [l1, l2]

@pytest.fixture
def student(department, curriculum):
    user = User.objects.create(college_id="2025001", role="student", department=department)
    return StudentProfile.objects.create(
        user=user,
        join_date_year=2025,
        curriculum=curriculum,
        total_hours=0,
    )

@pytest.fixture
def student_no_curriculum(department):
    user = User.objects.create(college_id="2025002", role="student", department=department)
    return StudentProfile.objects.create(
        user=user,
        join_date_year=2025,
        curriculum=None,
    )

@pytest.fixture
def courses(admin_user, department):
    c1 = Course.objects.create(course_code="cs101", course_name="Intro", credit_hours=3, created_by=admin_user)
    c2 = Course.objects.create(course_code="cs102", course_name="Advanced", credit_hours=3, created_by=admin_user)
    c2.prerequisites.add(c1)
    
    e1 = Course.objects.create(course_code="elec1", course_name="Elective 1", credit_hours=3, created_by=admin_user)
    e1.prerequisites.add(c1)
    return {"cs101": c1, "cs102": c2, "elec1": e1}

@pytest.fixture
def slots(levels, courses):
    s1 = CourseSlot.objects.create(
        curriculum_level=levels[0],
        type="REQUIRED",
        course=courses["cs101"],
        semester="1",
    )
    s2 = CourseSlot.objects.create(
        curriculum_level=levels[1],
        type="REQUIRED",
        course=courses["cs102"],
        semester="2",
    )
    s_elec = CourseSlot.objects.create(
        curriculum_level=levels[1],
        type="ELECTIVE",
        semester="1",
    )
    s_elec.eligible_courses.add(courses["elec1"])
    return {"s1": s1, "s2": s2, "s_elec": s_elec}

@pytest.mark.django_db
class TestEligibilityService:

    @pytest.mark.parametrize("hours,expected_level", [
        (0, 1),
        (15, 1),
        (30, 2),
        (45, 2),
    ])
    def test_student_at_various_credit_hours_returns_correct_level(self, student, curriculum, levels, hours, expected_level):
        student.total_hours = hours
        student.save()
        level = calculate_student_level(student, curriculum)
        assert level == expected_level

    def test_no_curriculum_assigned_raises_value_error(self, student_no_curriculum):
        with pytest.raises(ValueError, match="no assigned curriculum"):
            get_eligible_required_slots(student_no_curriculum)
            
    def test_student_without_completed_prereqs_returns_level_1_slots_only(self, student, slots):
        eligible = get_eligible_required_slots(student)
        assert slots["s1"] in eligible
        assert slots["s2"] not in eligible

    def test_student_with_completed_prereqs_returns_next_level_slots(self, student, slots):
        Enrollment.objects.create(
            student=student,
            course_slot=slots["s1"],
            status="completed",
            grade=90,
            academic_year="2025/2026",
        )
        student.total_hours = 30
        student.save()
        
        eligible = get_eligible_required_slots(student)
        assert slots["s1"] not in eligible
        assert slots["s2"] in eligible
        
    def test_elective_slot_with_prereqs_met_returns_eligible_course(self, student, slots, courses):
        Enrollment.objects.create(
            student=student,
            course_slot=slots["s1"],
            status="completed",
            grade=90,
            academic_year="2025/2026",
        )
        student.total_hours = 30
        student.save()
        
        eligible = get_eligible_elective_slots(student)
        assert len(eligible) == 1
        assert eligible[0]["slot"] == slots["s_elec"]
        assert courses["elec1"] in eligible[0]["available_courses"]
        
    def test_enrollment_prereq_validation_fails_when_unmet(self, student, slots):
        with pytest.raises(ValidationError) as exc_info:
            validate_enrollment_prerequisites(student, slots["s2"])
        assert "Missing prerequisite: cs101" in str(exc_info.value)
