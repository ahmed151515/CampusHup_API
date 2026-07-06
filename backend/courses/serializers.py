from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Course, Enrollment, CourseFaculty, CourseSlot, Curriculum, CurriculumLevel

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

class LowercasePrimaryKeyRelatedField(serializers.PrimaryKeyRelatedField):
    def to_internal_value(self, data):
        if isinstance(data, str):
            data = data.strip().lower()
        return super().to_internal_value(data)

class CourseSerializer(serializers.ModelSerializer):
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
            "description",
            "credit_hours",
            "is_active",
            "created_at",
            "updated_at",
            "created_by",
            "prerequisites",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "created_by"]

    def to_internal_value(self, data):
        if isinstance(data, dict) and "course_code" in data:
            if isinstance(data["course_code"], str):
                data = data.copy()
                data["course_code"] = data["course_code"].strip().lower()
        return super().to_internal_value(data)

    def validate_course_code(self, value):
        return value.strip().lower()

class EnrollmentSerializer(serializers.ModelSerializer):
    grade = serializers.SerializerMethodField()
    student_name = serializers.CharField(
        source="student.user.get_full_name", read_only=True
    )
    course_slot = serializers.PrimaryKeyRelatedField(
        queryset=CourseSlot.objects.all(),
    )
    course_name = serializers.CharField(
        source="course_slot.course.course_name", read_only=True
    )
    course_code = serializers.CharField(
        source="course_slot.course.course_code", read_only=True
    )

    class Meta:
        model = Enrollment
        fields = [
            "id",
            "student",
            "student_name",
            "course_slot",
            "course_name",
            "course_code",
            "status",
            "grade",
            "enrolled_at",
        ]
        read_only_fields = ["id", "enrolled_at"]
        extra_kwargs = {
            "student": {"required": False},
        }

    def get_grade(self, obj):
        return numeric_grade_to_v1_letter(obj.grade)

    def validate(self, attrs):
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

class CourseFacultySerializer(serializers.ModelSerializer):
    faculty_name = serializers.CharField(
        source="faculty.user.get_full_name", read_only=True
    )

    class Meta:
        model = CourseFaculty
        fields = ["id", "faculty", "faculty_name", "course", "academic_year", "semester", "is_active"]
        read_only_fields = ["id", "course"]

class CurriculumSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curriculum
        fields = ["id", "department", "name", "catalog_year", "graduation_min_credits", "max_credits_per_semester", "max_credits_per_summer", "is_active"]

class CurriculumLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = CurriculumLevel
        fields = ["id", "curriculum", "level_number", "min_credits"]

class CourseSlotSerializer(serializers.ModelSerializer):
    course_name = serializers.CharField(source="course.course_name", read_only=True)

    class Meta:
        model = CourseSlot
        fields = [
            "id",
            "curriculum_level",
            "type",
            "course",
            "course_name",
            "eligible_courses",
            "semester",
            "is_active",
        ]

