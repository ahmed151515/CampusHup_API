import datetime
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from attendances.serializers import (
    CourseAttendanceSummarySerializer,
    AttendanceSessionSerializer,
    FacultySessionDetailSerializer,
    StudentAttendanceStatsSerializer,
)
from attendances.models import (
    Attendance,
    AttendanceSession,
)
from django.core.cache import cache
from common.permissions import (
    IsEnroll,
    IsFacultyOfCourse,
    IsFacultyOrAdmin,
)
from rest_framework.response import Response
from rest_framework import status
from uuid import uuid4
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers
from django.db.models import Q, F, Count, ExpressionWrapper, DecimalField
from attendances.docs import attendance_view_schema, MessageSerializer
from drf_spectacular.utils import extend_schema, OpenApiExample


@attendance_view_schema
class AttendanceViewSet(viewsets.GenericViewSet):
    def get_permissions(self):

        classes = [IsAuthenticated]

        match self.action:
            case "list_session" | "details_session" | "course_summary":
                classes.append(IsFacultyOrAdmin)
            case "create_session" | "extend_session" | "bulk_mark_present":
                classes.append(IsFacultyOfCourse)
            case "mark_attendance" | "me":
                classes.append(IsEnroll)
            case _:
                pass

        return [p() for p in classes]

    def get_serializer_class(self):
        serializer_class = None
        match self.action:
            case "list_session" | "create_session" | "extend_session":
                serializer_class = AttendanceSessionSerializer
            case "details_session":
                serializer_class = FacultySessionDetailSerializer
            case "course_summary":
                serializer_class = CourseAttendanceSummarySerializer
            case "me":
                serializer_class = StudentAttendanceStatsSerializer
            case _:
                pass

        return serializer_class

    @property
    def course_code(self):
        """Extract ``course_code`` from URL kwargs."""
        return self.kwargs.get("course_code", "")

    def get_queryset(self, session_id=None):

        qs = AttendanceSession.objects.filter(course_id=self.course_code)
        match self.action:
            case "list_session":
                return qs.annotate(
                    total_students=Count(
                        "course__required_slots__enrollments",
                        distinct=True,
                    ),
                    present_count=Count(
                        "attendances",
                        filter=Q(
                            attendances__is_present=True,
                        ),
                        distinct=True,
                    ),
                ).order_by("-start_at")
            case "details_session":
                return (
                    qs.filter(id=session_id)
                    .prefetch_related("attendances__student__user")
                    .annotate(
                        total_students=Count(
                            "course__required_slots__enrollments",
                            distinct=True,
                        ),
                        present_count=Count(
                            "attendances",
                            filter=Q(
                                attendances__is_present=True,
                            ),
                            distinct=True,
                        ),
                    )
                    .order_by("-start_at")
                )
            case "create_session" | "extend_session":
                return qs.filter(end_at__gt=timezone.now()).annotate(
                    total_students=Count(
                        "course__required_slots__enrollments",
                        distinct=True,
                    ),
                    present_count=Count(
                        "attendances",
                        filter=Q(
                            attendances__is_present=True,
                        ),
                        distinct=True,
                    ),
                )
            case _:
                raise NotImplementedError(f"get_queryset not implemented for action: {self.action}")

    def _get_course_summary_data(self):
        total_sessions = AttendanceSession.objects.filter(
            course_id=self.course_code
        ).count()

        students = (
            Attendance.objects.filter(session__course_id=self.course_code)
            .select_related("student__user")
            .values(
                "student__pk",
                "student__user__first_name",
                "student__user__last_name",
            )
            .annotate(
                present_count=Count(
                    "id",
                    filter=Q(is_present=True),
                )
            )
            .distinct()
        )

        return {
            "total_sessions": total_sessions,
            "students": [
                {
                    "student_id": s["student__pk"],
                    "student_name": f"{s['student__user__first_name']} {s['student__user__last_name']}",
                    "present_count": s["present_count"],
                    "total_sessions": total_sessions,
                }
                for s in students
            ],
        }

    def _get_student_stats(self):
        qs = AttendanceSession.objects.filter(course_id=self.course_code)
        return qs.filter(
            attendances__student=self.request.user.profile
        ).aggregate(
            total_sessions=Count(
                "id",
                distinct=True,
            ),
            present_count=Count(
                "attendances",
                filter=Q(
                    attendances__student=self.request.user.profile,
                    attendances__is_present=True,
                ),
                distinct=True,
            ),
        )

    @action(detail=False, methods=["get"], url_path="sessions")
    def list_session(self, request, **kwargs):
        qs = self.get_queryset()
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path=r"sessions/(?P<session_id>\d+)")
    def details_session(self, request, session_id, **kwargs):
        session = self.get_queryset(session_id=session_id).first()
        if not session:
            return Response(
                {"message": "Session not found"},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = self.get_serializer(session)
        return Response(serializer.data)

    @extend_schema(
        summary="Create attendance session",
        description="Creates a new attendance session. Business rules: duration is 10 minutes, generates a six-character code, only one active session may exist per course. If an active session already exists, returns the existing active session. Requires teaching faculty or admin privileges.",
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
    )
    @list_session.mapping.post
    def create_session(self, request, **kwargs):
        session = None
        qs = self.get_queryset()
        is_active_session = qs.exists()
        if not is_active_session:
            session = AttendanceSession.start_session(
                course=self.course_code,
                user=request.user.profile,
            )
            cache.set(
                f"attendances_session_{session.code}",
                session.id,
                timeout=AttendanceSession.DEFAULT_DURATION.total_seconds().__int__(),
            )
            session.total_students = session.attendances.count()
            session.present_count = session.attendances.filter(is_present=True).count()
        else:
            session = qs.first()

        serializer = self.get_serializer(session)

        status_code = (
            status.HTTP_200_OK if is_active_session else status.HTTP_201_CREATED
        )
        return Response(serializer.data, status=status_code)

    @action(
        detail=False, methods=["patch"], url_path=r"sessions/(?P<session_id>\d+)/extend"
    )
    def extend_session(self, request, session_id, **kwargs):
        session = get_object_or_404(
            AttendanceSession, pk=session_id, course_id=self.course_code
        )

        session.extend_session()
        cache.set(
            f"attendances_session_{session.code}",
            session.id,
            timeout=AttendanceSession.DEFAULT_DURATION.total_seconds().__int__(),
        )

        return Response(
            {"message": "Session extended successfully"}, status=status.HTTP_200_OK
        )

    @action(
        detail=False, methods=["patch"], url_path=r"sessions/(?P<session_id>\d+)/bulk-present"
    )
    def bulk_mark_present(self, request, session_id, **kwargs):
        session = get_object_or_404(
            AttendanceSession, pk=session_id, course_id=self.course_code
        )
        
        updated_count = session.attendances.filter(is_present=False).update(is_present=True)
        # session.present_count += updated_count
        session.save()
        
        return Response(
            {"message": f"Successfully marked {updated_count} students as present"}, 
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=["post"])
    def mark_attendance(self, request, **kwargs):
        code = request.data.get("code")
        if not code:
            return Response(
                {"message": "Code is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        code = code.lower()
        session_id = cache.get(f"attendances_session_{code}", "")
        if not session_id:
            return Response(
                {"message": "session code invalid or expired"},
                status=status.HTTP_404_NOT_FOUND,
            )

        attendance = get_object_or_404(
            Attendance, session_id=session_id, student=request.user.profile
        )
        if attendance.is_present:
            return Response(
                {"message": "Attendance already marked"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        attendance.is_present = True
        attendance.save(update_fields=["is_present"])
        return Response(
            {"message": "Attendance marked successfully"},
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"], url_path="me")
    def me(self, request, **kwargs):
        data = self._get_student_stats()
        serializer = self.get_serializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="summary")
    def course_summary(self, request, **kwargs):
        data = self._get_course_summary_data()
        serializer = self.get_serializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
