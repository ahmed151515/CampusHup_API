from rest_framework import viewsets
from common.permissions import IsAdmin
from ..models import User
from ..serializers import FacultySerializer
from .docs.faculty import faculty_view_schema

@faculty_view_schema
class FacultyViewSet(viewsets.ModelViewSet):
    serializer_class = FacultySerializer
    lookup_field = "college_id"
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(
            role="faculty",
            is_active=True,
        ).select_related("faculty_profile")

    def perform_create(self, serializer):
        from ..models import Department

        data = serializer.validated_data.copy()
        if "department" not in data:
            dept, _ = Department.objects.get_or_create(
                code="03", defaults={"name": "cs"}
            )
            data["department"] = dept
        user = User.objects.create_faculty(data)
        return user

    def perform_destroy(self, instance):
        # soft delete — never hard delete
        instance.is_active = False
        instance.save()
