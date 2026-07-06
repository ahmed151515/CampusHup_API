from rest_framework import serializers
from .models import User, StudentProfile, FacultyProfile, AdminProfile, Department


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["name", "code", "description"]


class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        fields = ["join_date_year", "gpa", "curriculum"]
        read_only_fields = ["gpa"]
        extra_kwargs = {
            "join_date_year": {"required": True},
            "curriculum": {"required": False, "allow_null": True},
        }


class FacultyProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = FacultyProfile
        fields = ""


class AdminProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdminProfile
        fields = ""


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "college_id",
            "department",
            "first_name",
            "last_name",
            "email",
            # "date_joined",
        ]
        extra_kwargs = {
            "college_id": {"required": True},
            "first_name": {"required": True},
            "last_name": {"required": True},
            "email": {"required": True},
            "department": {"required": False},
        }

    def update(self, instance, validated_data):

        # update user fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # update profile fields

        return instance


class StudentSerializer(UserSerializer):
    student_profile = StudentProfileSerializer()

    class Meta(UserSerializer.Meta):
        model = User
        fields = UserSerializer.Meta.fields + ["student_profile"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("student_profile", None)

        # update user fields
        instance = super().update(instance, validated_data)

        # update profile fields
        if profile_data:
            profile = instance.student_profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


class FacultySerializer(UserSerializer):
    faculty_profile = FacultyProfileSerializer(required=False)

    class Meta(UserSerializer.Meta):
        model = User
        fields = UserSerializer.Meta.fields + ["faculty_profile"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("faculty_profile", None)

        instance = super().update(instance, validated_data)

        if profile_data:
            profile = instance.faculty_profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


class AdminSerializer(UserSerializer):
    admin_profile = AdminProfileSerializer(required=False)

    class Meta(UserSerializer.Meta):
        model = User
        fields = UserSerializer.Meta.fields + ["admin_profile"]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("admin_profile", None)

        instance = super().update(instance, validated_data)

        if profile_data:
            profile = instance.admin_profile
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


class DepartmentCourseSerializer(serializers.ModelSerializer):
    """Department course list representation.

    Returns exactly: course_code, course_name, credit_hours, semester, and prerequisites.
    """

    prerequisites = serializers.SlugRelatedField(
        many=True,
        read_only=True,
        slug_field="course_code",
    )
    semester = serializers.SerializerMethodField()

    class Meta:
        from courses.models import Course

        model = Course
        fields = [
            "course_code",
            "course_name",
            "credit_hours",
            "semester",
            "prerequisites",
        ]

    def get_semester(self, obj) -> str:
        slot = obj.required_slots.first()
        if slot:
            return slot.semester
        slot_elec = obj.elective_slots.first()
        if slot_elec:
            return slot_elec.semester
        return "1"
