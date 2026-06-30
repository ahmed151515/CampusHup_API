# backward-compat shim — all callers outside courses should import from common.eligibility
from common.eligibility import (
    calculate_student_level,
    get_eligible_required_slots,
    get_eligible_elective_slots,
    validate_enrollment_prerequisites,
)

__all__ = [
    "calculate_student_level",
    "get_eligible_required_slots",
    "get_eligible_elective_slots",
    "validate_enrollment_prerequisites",
]

