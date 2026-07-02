from rest_framework import serializers
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample, OpenApiResponse
from .serializers import (
    AttendanceSessionSerializer,
    FacultySessionDetailSerializer,
    StudentAttendanceStatsSerializer,
    CourseAttendanceSummarySerializer,
)

class MessageSerializer(serializers.Serializer):
    message = serializers.CharField()

class AttendanceCodeSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6)

attendance_view_schema = extend_schema_view(
    list_session=extend_schema(
        summary="List attendance sessions",
        description="Returns all sessions ordered by `start_at` descending. Counts reflect enrolled students at query time, not at session creation time. Requires teaching faculty or admin privileges.",
        tags=["Attendance"],
        responses={200: AttendanceSessionSerializer(many=True)},
        examples=[
            OpenApiExample(
                "Successful response",
                value=[{
                    "id": 1,
                    "start_at": "2023-10-01T10:00:00Z",
                    "end_at": "2023-10-01T10:10:00Z",
                    "is_active": True,
                    "total_students": 50,
                    "present_count": 45,
                    "absent_count": 5,
                    "code": "3f8a1b"
                }],
                response_only=True,
                status_codes=["200"],
            )
        ]
    ),
    details_session=extend_schema(
        summary="Get attendance session details",
        description="Returns a single attendance session with session statistics, all attendance records, student names, and presence/absence status. Requires teaching faculty or admin privileges.",
        tags=["Attendance"],
        responses={
            200: FacultySessionDetailSerializer,
            404: MessageSerializer,
        },
        examples=[
            OpenApiExample(
                "Session not found",
                value={"message": "Session not found"},
                response_only=True,
                status_codes=["404"],
            )
        ]
    ),
    extend_session=extend_schema(
        summary="Extend attendance session",
        description="Resets `end_at` to 10 minutes from the time of the request, regardless of whether the session was already expired. The code remains unchanged. The cache expiration is refreshed. Requires teaching faculty or admin privileges.",
        tags=["Attendance"],
        request=None,
        responses={
            200: MessageSerializer,
            403: MessageSerializer,
            404: MessageSerializer,
        },
        examples=[
            OpenApiExample(
                "Session extended",
                value={"message": "Session extended successfully"},
                response_only=True,
                status_codes=["200"],
            )
        ]
    ),
    mark_attendance=extend_schema(
        summary="Mark attendance",
        description="Marks the authenticated student as present. Business rules: student must be enrolled in the course, session code must be active, duplicate submissions are rejected. Requires student role.",
        tags=["Attendance"],
        request=AttendanceCodeSerializer,
        responses={
            200: MessageSerializer,
            400: MessageSerializer,
            403: MessageSerializer,
            404: MessageSerializer,
        },
        examples=[
            OpenApiExample(
                "Valid request",
                value={"code": "3f8a1b"},
                request_only=True,
            ),
            OpenApiExample(
                "Attendance marked",
                value={"message": "Attendance marked successfully"},
                response_only=True,
                status_codes=["200"],
            ),
            OpenApiExample(
                "Already marked",
                value={"message": "Attendance already marked"},
                response_only=True,
                status_codes=["400"],
            ),
            OpenApiExample(
                "Invalid code",
                value={"message": "session code invalid or expired"},
                response_only=True,
                status_codes=["404"],
            )
        ]
    ),
    me=extend_schema(
        summary="Get my attendance summary",
        description="Returns attendance statistics (total sessions, present/absent count, attendance percentage) for the authenticated student. Requires student role.",
        tags=["Attendance"],
        responses={
            200: StudentAttendanceStatsSerializer,
            403: MessageSerializer,
        }
    ),
    course_summary=extend_schema(
        summary="Get course attendance summary",
        description="Returns course-wide attendance statistics including stats for every enrolled student. Requires teaching faculty or admin privileges.",
        tags=["Attendance"],
        responses={
            200: CourseAttendanceSummarySerializer,
            403: MessageSerializer,
        }
    ),
)
