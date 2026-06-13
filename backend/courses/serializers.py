from rest_framework import serializers
from .models import Course, Enrollment, CourseFaculty


NUMERIC_TO_V1_LETTER_SCALE = [
    (95, "A+"),
    (90, "A"),
    (85, "B+"),
    (80, "B"),
    (75, "C+"),
    (70, "C"),
    (60, "D"),
    (0, "F"),
]


def numeric_grade_to_v1_letter(score):
    if score is None:
        return None

    for minimum_score, letter_grade in NUMERIC_TO_V1_LETTER_SCALE:
        if score >= minimum_score:
            return letter_grade

    return None


class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = [
            "course_code",
            "course_name",
            "description",
            "credit_hours",
            "department",
            "semester",
            "is_active",
            "created_at",
            "updated_at",
            "created_by",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "created_by"]

        extra_kwargs = {
            "department": {"required": False},
        }

    def to_internal_value(self, data):
        """Normalize course_code to lowercase and strip whitespace before validation (e.g. UniqueValidator) runs."""
        if isinstance(data, dict) and "course_code" in data:
            if isinstance(data["course_code"], str):
                data = data.copy()
                data["course_code"] = data["course_code"].strip().lower()
        return super().to_internal_value(data)

    def validate_course_code(self, value):
        """Task 7 — normalize course_code at the serializer level too."""
        return value.strip().lower()


class EnrollmentSerializer(serializers.ModelSerializer):
    # V1 CONTRACT: Do NOT add full_clean() here.
    # Prerequisite validation is a v2-only feature (EnrollmentSerializerV2).
    # Adding full_clean() to this serializer will break v1 enrollment.
    grade = serializers.SerializerMethodField()
    student_name = serializers.CharField(
        source="student.user.get_full_name", read_only=True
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
        read_only_fields = ["id", "enrolled_at", "course"]

    def get_grade(self, obj):
        return numeric_grade_to_v1_letter(obj.grade)


class CourseFacultySerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(
        source="faculty.user.get_full_name", read_only=True
    )

    class Meta:
        model = CourseFaculty
        fields = ["id", "faculty", "faculty_name", "course", "role", "assigned_at"]
        read_only_fields = ["id", "assigned_at", "course"]
