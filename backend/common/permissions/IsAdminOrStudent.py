from rest_framework.permissions import BasePermission

class IsAdminOrStudent(BasePermission):
    """Allow admins and students. Block faculty and unauthenticated."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ("admin", "student")
        )
