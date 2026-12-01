from rest_framework.permissions import BasePermission
from common.permissions import IsFacultyOfCourse, IsEnroll
from courses.models import CourseFaculty, Enrollment

class IsAssignedFaculty(IsFacultyOfCourse):
    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if not hasattr(user, "faculty_profile"):
            return False

        # Resolve the course from the object.
        if hasattr(obj, "course_id"):
            course_id = obj.course_id          # Assignment
        elif hasattr(obj, "assignment"):
            course_id = obj.assignment.course_id  # Submission
        else:
            return False

        return CourseFaculty.objects.filter(
            course_id=course_id,
            faculty=user.faculty_profile,
        ).exists()

class IsEnrolledStudent(IsEnroll):
    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if not hasattr(user, "student_profile"):
            return False

        if hasattr(obj, "course_id"):
            course_id = obj.course_id
        elif hasattr(obj, "assignment"):
            course_id = obj.assignment.course_id
        else:
            return False

        return Enrollment.objects.filter(
            student=user.student_profile,
            course_slot__course_id=course_id,
            status="active",
        ).exists()

class IsSubmissionOwner(BasePermission):
    """
    Allow a student to access only their own submissions.
    Combined with IsEnroll for full permission checks.
    """

    message = "You can only access your own submissions."

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if not hasattr(user, "student_profile"):
            return False
        return obj.student == user.student_profile
