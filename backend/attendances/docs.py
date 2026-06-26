"""
Applies drf-spectacular schema decorations to AttendanceViewSet.
Imported at startup via AttendanceConfig.ready() for side effects only.
"""
from rest_framework import serializers
from drf_spectacular.utils import extend_schema, OpenApiExample
from .view import AttendanceViewSet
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

AttendanceViewSet.list_session = extend_schema(
    summary="List attendance sessions",
    description="Returns all sessions ordered by `start_at` descending. Counts reflect enrolled students at query time, not at session creation time.",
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
)(AttendanceViewSet.list_session)

AttendanceViewSet.details_session = extend_schema(
    summary="Get attendance session details",
    description="Returns a single attendance session with:\n\n- session statistics\n- all attendance records\n- student names\n- present and absent status",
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
)(AttendanceViewSet.details_session)

AttendanceViewSet.create_session = extend_schema(
    summary="Create attendance session",
    description="Creates a new attendance session.\n\nBusiness rules:\n\n- duration is 10 minutes\n- generates a six-character code\n- only one active session may exist per course\n- if an active session already exists,\n  returns the existing session\n- Expired sessions are ignored — a new session can always be started after the current one expires.\n- stores the code in cache",
    tags=["Attendance"],
    request=None,
    responses={
        201: AttendanceSessionSerializer,
        200: AttendanceSessionSerializer,
        403: MessageSerializer,
    },
    examples=[
        OpenApiExample(
            "Session created successfully",
            value={
                "id": 1,
                "start_at": "2023-10-01T10:00:00Z",
                "end_at": "2023-10-01T10:10:00Z",
                "is_active": True,
                "total_students": 50,
                "present_count": 0,
                "absent_count": 50,
                "code": "3f8a1b"
            },
            response_only=True,
            status_codes=["201"],
        ),
        OpenApiExample(
            "Permission denied",
            value={"message": "You do not have permission to perform this action."},
            response_only=True,
            status_codes=["403"],
        )
    ]
)(AttendanceViewSet.create_session)

AttendanceViewSet.extend_session = extend_schema(
    summary="Extend attendance session",
    description="Resets `end_at` to 10 minutes from the time of the request, regardless of whether the session was already expired.\n\nThe code remains unchanged.\n\nThe cache expiration is refreshed.",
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
)(AttendanceViewSet.extend_session)

AttendanceViewSet.mark_attendance = extend_schema(
    summary="Mark attendance",
    description="Marks the authenticated student as present.\n\nBusiness rules:\n\n- student must be enrolled\n- code must be active\n- code validation uses cache\n- duplicate submissions are rejected",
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
)(AttendanceViewSet.mark_attendance)

AttendanceViewSet.me = extend_schema(
    summary="Get my attendance summary",
    description="Returns attendance statistics for the\nauthenticated student.\n\nIncludes:\n\n- total sessions\n- present count\n- absent count\n- attendance percentage",
    tags=["Attendance"],
    responses={
        200: StudentAttendanceStatsSerializer,
        403: MessageSerializer,
    }
)(AttendanceViewSet.me)

AttendanceViewSet.course_summary = extend_schema(
    summary="Get course attendance summary",
    description="Returns course-wide attendance statistics.\n\nIncludes:\n\n- total sessions\n- every enrolled student\n- present count\n- absent count\n- attendance percentage",
    tags=["Attendance"],
    responses={
        200: CourseAttendanceSummarySerializer,
        403: MessageSerializer,
    }
)(AttendanceViewSet.course_summary)
