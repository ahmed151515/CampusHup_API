from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from common.permissions import IsAdmin
from courses.models import CourseFaculty, Course
from courses.serializers import CourseFacultySerializer
from .docs.course_faculty import course_faculty_view_schema


@course_faculty_view_schema
class CourseFacultyViewSet(viewsets.ModelViewSet):
    serializer_class = CourseFacultySerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        course_pk = self.kwargs.get("course_course_code") or self.kwargs.get("course_pk")
        if course_pk:
            return CourseFaculty.objects.filter(course__course_code__iexact=course_pk)
        return CourseFaculty.objects.all()

    def create(self, request, *args, **kwargs):
        course_pk = self.kwargs.get("course_course_code") or self.kwargs.get("course_pk")
        try:
            course = Course.objects.get(course_code__iexact=course_pk)
        except Course.DoesNotExist:
            return Response({"detail": "Course not found."}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        faculty = serializer.validated_data.get("faculty")
        academic_year = serializer.validated_data.get("academic_year")
        semester = serializer.validated_data.get("semester")

        # 1. If the same doctor is submitted for the same term -> 400
        if CourseFaculty.objects.filter(
            course=course,
            faculty=faculty,
            academic_year=academic_year,
            semester=semester,
            is_active=True
        ).exists():
            return Response(
                {"detail": "This faculty member is already assigned to this course for this term."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 2. Deactivate the existing active assignment for the same term before creating new
        CourseFaculty.objects.filter(
            course=course,
            academic_year=academic_year,
            semester=semester,
            is_active=True
        ).update(is_active=False)

        serializer.save(course=course)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"], url_path="deactivate")
    def deactivate(self, request, course_pk=None, pk=None):
        cf = self.get_object()
        cf.is_active = False
        cf.save()
        return Response(self.get_serializer(cf).data, status=status.HTTP_200_OK)
