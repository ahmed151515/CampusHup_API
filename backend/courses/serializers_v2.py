"""
courses/serializers_v2.py — Tasks 8 & 9
=========================================

Task 8: EnrollmentSerializerV2 — identical to v1 + prerequisite gate in validate().
Task 9: CourseSerializerV2    — identical to v1 CourseSerializer + prerequisites field.

The v1 serializers (serializers.py) are never modified.

Plan reference: plan.md § Tasks 8-9
"""

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Course, CourseSlot, Enrollment, Curriculum, CurriculumLevel
from .serializers import CourseSerializer


class LowercasePrimaryKeyRelatedField(serializers.PrimaryKeyRelatedField):
    """PrimaryKeyRelatedField that normalizes string inputs to lowercase.

    Avoids Case-Sensitivity mismatch errors on lookups.
    """

    def to_internal_value(self, data):
        if isinstance(data, str):
            data = data.strip().lower()
        return super().to_internal_value(data)


class EnrollmentSerializerV2(serializers.ModelSerializer):
    """v2 enrollment serializer with prerequisite gate.

    Accepted payload:
        {
            "student":     <student_profile_pk>,   # required for admin; injected for students
            "course_slot": <course_slot_pk>        # integer PK of the target CourseSlot
        }

    Raises 400 with {"course_slot": ["Missing prerequisite: <code>"]}
    when the student has not completed all prerequisites of the target slot's course.
    """

    student_name = serializers.CharField(
        source="student.user.get_full_name", read_only=True
    )
    course_slot = serializers.PrimaryKeyRelatedField(
        queryset=CourseSlot.objects.all(),
    )

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "student_name",
            "course_slot",
            "status",
            "grade",
            "enrolled_at",
        ]
        read_only_fields = ["id", "enrolled_at"]
        extra_kwargs = {
            # Optional for students (view injects request.user.student_profile);
            # required for admins enrolling someone else.
            "student": {"required": False},
        }

    def validate(self, attrs):
        """Run model-layer prerequisite validation for v2 enrollment."""
        instance_data = {}
        if self.instance is not None:
            instance_data = {
                "student": self.instance.student,
                "course_slot": self.instance.course_slot,
                "status": self.instance.status,
                "grade": self.instance.grade,
            }
        instance_data.update(attrs)
        instance = Enrollment(**instance_data)
        if self.instance is not None:
            instance.pk = self.instance.pk
        try:
            instance.clean()
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.message_dict) from exc
        return attrs


# ---------------------------------------------------------------------------
# Task 9 — CourseSerializerV2
# ---------------------------------------------------------------------------


class CourseSerializerV2(CourseSerializer):
    """v2 — adds the `prerequisites` field to the course representation.

    Everything else is identical to the v1 CourseSerializer.
    The v1 CourseSerializer (serializers.py) is never modified.
    """

    # Expose prerequisite course codes as a flat list of strings.
    # Using SlugRelatedField keeps the response lightweight (just the PK/code)
    # and avoids nested serializer recursion.
    prerequisites = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="course_code",
    )

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ["prerequisites"]


class CurriculumSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curriculum
        fields = ["id", "department", "name", "catalog_year", "graduation_min_credits", "max_credits_per_semester", "max_credits_per_summer", "is_active"]


class CurriculumLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = CurriculumLevel
        fields = ["id", "curriculum", "level_number", "min_credits"]


class CourseSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = CourseSlot
        fields = ["id", "curriculum_level", "type", "course", "eligible_courses", "semester", "is_active"]


