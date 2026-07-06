from rest_framework import viewsets, status
from accounts.permissions import IsAdminOrReadOnly
from ..models import Department
from ..serializers import DepartmentSerializer, DepartmentCourseSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from .docs.department import department_view_schema


@department_view_schema
class DepartmentViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for Department records. Base URL: ``/api/v1/departments/``

    **Permission:** Read (list/retrieve) → any authenticated user. Write (create/update/delete) → admin only.
    Lookup field is ``code`` (the department's primary key), not ``id``.
    """

    queryset = Department.objects.all().order_by("name")
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "code"

    # @action(detail=True, methods=["get"], url_path="courses")
    # def courses(self, request, code=None):
    #     try:
    #         department = Department.objects.get(code__iexact=code.strip())
    #     except Department.DoesNotExist:
    #         return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

    #     from courses.models import Course
    #     from django.db.models import Q
        
    #     courses = (
    #         Course.objects.filter(
    #             Q(required_slots__curriculum_level__curriculum__department=department) |
    #             Q(elective_slots__curriculum_level__curriculum__department=department)
    #         )
    #         .distinct()
    #         .prefetch_related("prerequisites")
    #         .filter(is_active=True)
    #         .order_by("course_code")
    #     )
    #     serializer = DepartmentCourseSerializer(courses, many=True)
    #     return Response(serializer.data, status=status.HTTP_200_OK)
