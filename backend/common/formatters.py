def format_required_slots(slots: list) -> list[dict]:
    """Serialize eligible required CourseSlots to API-ready dicts.

    Import from here instead of duplicating the response shape in each view.
    """
    return [
        {
            "slot_id": slot.id,
            "course_code": slot.course.course_code if slot.course else None,
            "type": slot.type,
        }
        for slot in slots
    ]

def format_elective_slots(slot_dicts: list[dict]) -> list[dict]:
    """Serialize eligible elective slot dicts to API-ready dicts.

    Each element must have shape: ``{"slot": CourseSlot, "available_courses": [Course, ...]}``.
    """
    return [
        {
            "slot_id": entry["slot"].id,
            "available_courses": [
                {"course_code": c.course_code} for c in entry["available_courses"]
            ],
        }
        for entry in slot_dicts
    ]
