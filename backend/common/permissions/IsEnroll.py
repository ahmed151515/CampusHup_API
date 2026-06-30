from rest_framework import permissions
from courses.models import Enrollment

class IsEnroll(permissions.BasePermission):
    message = "Only students enrolled in this course can access this resource."

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
            
        if getattr(user, "role", None) != "student":
            return False
            
        course_code = view.kwargs.get("course_code", "").strip().lower()
        if course_code:
            # We support checking via student_profile or college_id
            if hasattr(user, "student_profile"):
                return Enrollment.objects.filter(
                    course_slot__course_id=course_code,
                    student=user.student_profile,
                    #status="active"
                ).exists()
            else:
                return Enrollment.objects.filter(
                    course_slot__course_id=course_code, 
                    student_id=user.college_id,
                   # status="active"
                ).exists()
                
        return True

   