from rest_framework.permissions import BasePermission

class IsStudent(BasePermission):
    """Allow only authenticated users whose role is 'student' and who have a student_profile."""
    message = "Only students can access this endpoint."

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and getattr(request.user, "role", None) == "student"
            and hasattr(request.user, "student_profile")
        )
