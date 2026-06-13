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

from .models import Course, Enrollment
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
            "student": <student_profile_pk>,   # same as v1
            "course":  "<course_code>"         # same as v1 (read_only in v1, writable here)
        }

    Raises 400 with:
        {"course": ["Missing prerequisite: <code>"]}
    when the student has not completed all prerequisites of the target course.
    """

    student_name = serializers.CharField(
        source="student.user.get_full_name", read_only=True
    )
    course = LowercasePrimaryKeyRelatedField(
        queryset=Course.objects.all(),
    )

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "student_name",
            "course",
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
                "course": self.instance.course,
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


class DepartmentCourseSerializerV2(serializers.ModelSerializer):
    """v2 — Department course list representation.

    Returns exactly: course_code, course_name, credit_hours, semester, and prerequisites.
    """
    prerequisites = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="course_code",
    )

    class Meta:
        model = Course
        fields = [
            "course_code",
            "course_name",
            "credit_hours",
            "semester",
            "prerequisites",
        ]

