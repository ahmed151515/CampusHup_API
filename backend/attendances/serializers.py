from rest_framework import serializers
from attendances.models import Attendance, AttendanceSession


class AttendanceStatsMixin:
    def get_absent_count(self, obj) -> int:
        total = (
            obj.get("total_sessions") if isinstance(obj, dict) else obj.total_students
        )
        present = (
            obj.get("present_count") if isinstance(obj, dict) else obj.present_count
        )
        return total - present

    def get_attendance_percentage(self, obj) -> float:
        total = (
            obj.get("total_sessions")
            if isinstance(obj, dict)
            else getattr(obj, "total_students", 0)
        )
        if not total:
            return 0.0
        present = (
            obj.get("present_count") if isinstance(obj, dict) else obj.present_count
        )
        return float(round(present / total * 100, 2))


class AttendanceSessionSerializer(AttendanceStatsMixin, serializers.ModelSerializer):
    total_students = serializers.IntegerField(read_only=True)
    present_count = serializers.IntegerField(read_only=True)
    absent_count = serializers.SerializerMethodField(read_only=True)

    is_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = AttendanceSession
        fields = (
            "id",
            "start_at",
            "end_at",
            "is_active",
            "total_students",
            "present_count",
            "absent_count",
            "code",
        )


class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source="student.user.get_full_name",
        read_only=True,
    )

    class Meta:
        model = Attendance
        fields = (
            "student",
            "student_name",
            "is_present",
            "created_at",
        )


class FacultySessionDetailSerializer(AttendanceStatsMixin, serializers.ModelSerializer):
    attendances = AttendanceSerializer(
        many=True,
        read_only=True,
    )

    total_students = serializers.IntegerField(read_only=True)

    present_count = serializers.IntegerField(read_only=True)

    absent_count = serializers.SerializerMethodField()

    class Meta:
        model = AttendanceSession
        fields = (
            "id",
            "start_at",
            "end_at",
            "total_students",
            "present_count",
            "absent_count",
            "attendances",
        )


class StudentAttendanceStatsSerializer(AttendanceStatsMixin, serializers.Serializer):
    total_sessions = serializers.IntegerField(read_only=True)
    present_count = serializers.IntegerField(read_only=True)
    absent_count = serializers.SerializerMethodField(read_only=True)
    attendance_percentage = serializers.SerializerMethodField(read_only=True)


class StudentCourseAttendanceSerializer(AttendanceStatsMixin, serializers.Serializer):
    student_name = serializers.CharField(read_only=True)
    student_id = serializers.CharField(read_only=True)
    total_sessions = serializers.IntegerField(read_only=True)
    present_count = serializers.IntegerField(read_only=True)
    absent_count = serializers.SerializerMethodField(read_only=True)
    attendance_percentage = serializers.SerializerMethodField(read_only=True)


class CourseAttendanceSummarySerializer(serializers.Serializer):
    total_sessions = serializers.IntegerField()
    students = StudentCourseAttendanceSerializer(many=True)
