from rest_framework import viewsets
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated

from .models import Material
from .permissions import IsFacultyOrAdminOrEnroll
from common.permissions import IsFacultyOrAdmin
from .serializers import MaterialSerializer
from .docs import material_view_schema


@material_view_schema
class MaterialViewSet(viewsets.ModelViewSet):
    """
    CRUD for course PDF materials.

    Permission matrix
    -----------------
    list / retrieve              → IsAuthenticated + IsFacultyOrAdminOrEnroll
    create                       → IsAuthenticated + IsFacultyOrAdmin
    update / partial_update / destroy → IsAuthenticated + IsFacultyOrAdmin
    """

    serializer_class = MaterialSerializer
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        """Return only materials that belong to the course in the URL."""
        return (
            Material.objects.filter(course_id=self.kwargs["course_code"])
            .select_related("uploaded_by", "course")
            .order_by("-uploaded_at")
        )

    def get_permissions(self):
        """
        Read actions → enrolled students.
        Write actions → faculty of the course.
        """
        if self.action in ("list", "retrieve"):
            permission_classes = [IsAuthenticated, IsFacultyOrAdminOrEnroll]
        else:
            permission_classes = [IsAuthenticated, IsFacultyOrAdmin]
        return [perm() for perm in permission_classes]

    def perform_create(self, serializer):
        """Inject the uploader (FacultyProfile) and course from the URL.

        Admin users have no faculty_profile; uploaded_by will be None in that case.
        """
        course_code = self.kwargs["course_code"]
        serializer.save(
            uploaded_by=getattr(self.request.user, "faculty_profile", None),
            course_id=course_code,
        )

    def perform_destroy(self, instance):
        """Block deletion if AI indexing is actively processing the file."""
        from rest_framework.exceptions import ValidationError
        if instance.indexing_status == Material.STATUS_INDEXING:
            raise ValidationError("Cannot delete material while AI indexing is in progress.")
        instance.delete()
