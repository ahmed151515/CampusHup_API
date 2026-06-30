from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from common.permissions import IsAdmin
from courses.models import Curriculum, CurriculumLevel, CourseSlot, Course
from courses.serializers_v2 import CurriculumSerializer, CurriculumLevelSerializer, CourseSlotSerializer

class CurriculumViewSet(viewsets.ModelViewSet):
    queryset = Curriculum.objects.all()
    serializer_class = CurriculumSerializer
    permission_classes = [IsAdmin]

class CurriculumLevelViewSet(viewsets.ModelViewSet):
    serializer_class = CurriculumLevelSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        curriculum_id = self.kwargs.get("curriculum_pk")
        if curriculum_id:
            return CurriculumLevel.objects.filter(curriculum_id=curriculum_id)
        return CurriculumLevel.objects.all()

    def perform_create(self, serializer):
        curriculum_id = self.kwargs.get("curriculum_pk")
        serializer.save(curriculum_id=curriculum_id)

class CourseSlotViewSet(viewsets.ModelViewSet):
    serializer_class = CourseSlotSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        level_id = self.kwargs.get("level_pk")
        if level_id:
            return CourseSlot.objects.filter(curriculum_level_id=level_id)
        return CourseSlot.objects.all()

    def perform_create(self, serializer):
        level_id = self.kwargs.get("level_pk")
        serializer.save(curriculum_level_id=level_id)

    @extend_schema(
        summary="Add an eligible course to a slot",
        description="Requires Admin permissions."
    )
    @action(detail=True, methods=["post"], url_path="eligible-courses")
    def add_eligible_course(self, request, **kwargs):
        slot = self.get_object()
        course_code = request.data.get("course_code") or request.data.get("course")
        if not course_code:
            return Response({"detail": "course_code is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            course = Course.objects.get(course_code__iexact=course_code)
            slot.eligible_courses.add(course)
            return Response(self.get_serializer(slot).data)
        except Course.DoesNotExist:
            return Response({"detail": "Course not found."}, status=status.HTTP_404_NOT_FOUND)

    @extend_schema(
        summary="Remove an eligible course from a slot",
        description="Requires Admin permissions."
    )
    @action(detail=True, methods=["delete"], url_path=r"eligible-courses/(?P<course_code>[^/.]+)")
    def remove_eligible_course(self, request, course_code=None, **kwargs):
        slot = self.get_object()
        try:
            course = Course.objects.get(course_code__iexact=course_code)
            slot.eligible_courses.remove(course)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Course.DoesNotExist:
            return Response({"detail": "Course not found."}, status=status.HTTP_404_NOT_FOUND)
