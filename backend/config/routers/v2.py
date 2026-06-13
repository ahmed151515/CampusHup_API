"""
config/routers/v2.py — Tasks 5, 6, 8 & 9
==========================================

v2 DefaultRouter. Viewsets are registered here as tasks are completed.
This file must never be modified to register v1 viewsets.
"""

from rest_framework.routers import DefaultRouter
from accounts.views.student import StudentViewSetV2          # Task 6
from courses.views.enrollment_v2 import EnrollmentViewSetV2  # Task 8
from courses.views.course_v2 import CourseViewSetV2          # Task 9

app_name = "v2"

router = DefaultRouter()

# Task 6
router.register(r"students", StudentViewSetV2, basename="v2-student")

# Task 8
router.register(r"enrollments", EnrollmentViewSetV2, basename="v2-enrollment")

# Task 9
router.register(r"courses", CourseViewSetV2, basename="v2-course")

urlpatterns = router.urls
