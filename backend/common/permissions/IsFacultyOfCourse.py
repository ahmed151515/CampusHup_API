from rest_framework import permissions
from courses.models import CourseFaculty


class IsFacultyOfCourse(permissions.BasePermission):
    message = "Only faculty assigned to this course can perform this action."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if getattr(user, "role", None) != "faculty":
            return False

        course_code = view.kwargs.get("course_code", "")

        # If there's a course_code in the URL, verify assignment.
        if course_code:
            # We support checking via faculty_profile or college_id
            if hasattr(user, "faculty_profile"):
                return CourseFaculty.objects.filter(
                    course_id=course_code,
                    faculty=user.faculty_profile,
                ).exists()
            else:
                return CourseFaculty.objects.filter(
                    course_id=course_code, faculty_id=user.college_id
                ).exists()
