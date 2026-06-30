from django.core.exceptions import ValidationError
from accounts.models import StudentProfile
from courses.models import Course, CourseSlot, Curriculum, Enrollment

def calculate_student_level(student_profile: StudentProfile, curriculum: Curriculum) -> int:
    """Return the student's current level number based on total_hours vs CurriculumLevel.min_credits."""
    levels = curriculum.levels.all().order_by("-level_number")
    for level in levels:
        if student_profile.total_hours >= level.min_credits:
            return level.level_number
    return 1

def _completed_course_codes(student_profile: StudentProfile) -> set:
    return set(
        Enrollment.objects.filter(
            student=student_profile,
            status="completed",
            course_slot__course__isnull=False
        ).values_list("course_slot__course__course_code", flat=True)
    )

def _unmet_prerequisite_codes(
    student_profile: StudentProfile,
    course: Course,
    completed_codes: set | None = None,
) -> list[str]:
    """Return course codes of unmet prerequisites for *course*."""
    if completed_codes is None:
        completed_codes = _completed_course_codes(student_profile)
    return [
        p.course_code
        for p in course.prerequisites.all()
        if p.course_code not in completed_codes
    ]

def _prerequisites_met(
    student_profile: StudentProfile,
    course: Course,
    completed_codes: set | None = None,
) -> bool:
    if not course:
        return True
    return len(_unmet_prerequisite_codes(student_profile, course, completed_codes)) == 0

def _assert_has_curriculum(student_profile: StudentProfile) -> None:
    if not student_profile.curriculum:
        raise ValueError("Student has no assigned curriculum.")

def get_eligible_required_slots(student_profile: StudentProfile) -> list[CourseSlot]:
    _assert_has_curriculum(student_profile)
    curriculum = student_profile.curriculum
    current_level = calculate_student_level(student_profile, curriculum)
    
    enrolled_slot_ids = Enrollment.objects.filter(
        student=student_profile,
        status__in=["completed", "active"]
    ).values_list("course_slot_id", flat=True)
    
    candidate_slots = CourseSlot.objects.filter(
        curriculum_level__curriculum=curriculum,
        curriculum_level__level_number__lte=current_level,
        type="REQUIRED",
        is_active=True
    ).exclude(id__in=enrolled_slot_ids).select_related("course").prefetch_related("course__prerequisites")
    
    completed_codes = _completed_course_codes(student_profile)
    return [
        slot for slot in candidate_slots
        if _prerequisites_met(student_profile, slot.course, completed_codes)
    ]

def get_eligible_elective_slots(student_profile: StudentProfile) -> list[dict]:
    _assert_has_curriculum(student_profile)
    curriculum = student_profile.curriculum
    current_level = calculate_student_level(student_profile, curriculum)
    
    completed_slot_ids = Enrollment.objects.filter(
        student=student_profile,
        status="completed"
    ).values_list("course_slot_id", flat=True)
    
    candidate_slots = CourseSlot.objects.filter(
        curriculum_level__curriculum=curriculum,
        curriculum_level__level_number=current_level,
        type="ELECTIVE",
        is_active=True
    ).exclude(id__in=completed_slot_ids).prefetch_related("eligible_courses__prerequisites")
    
    completed_codes = _completed_course_codes(student_profile)
    return _build_eligible_elective_slots(student_profile, candidate_slots, completed_codes)

def _build_eligible_elective_slots(student_profile, candidate_slots, completed_codes) -> list[dict]:
    eligible_slots = []
    for slot in candidate_slots:
        available = [
            c for c in slot.eligible_courses.all()
            if _prerequisites_met(student_profile, c, completed_codes)
        ]
        if available:
            eligible_slots.append({"slot": slot, "available_courses": available})
    return eligible_slots

def validate_enrollment_prerequisites(
    student_profile: StudentProfile, course_slot: CourseSlot
) -> None:
    """Raise ValidationError if the student has unmet prerequisites for *course_slot*.

    Called by Enrollment.clean() to enforce the rule at the domain layer.
    """
    if not course_slot.course:
        return
    unmet = _unmet_prerequisite_codes(student_profile, course_slot.course)
    if unmet:
        raise ValidationError(
            {"course_slot": [f"Missing prerequisite: {code}" for code in unmet]}
        )

