"""
config/routers/v2.py — Tasks 5, 6, 8 & 9
==========================================

v2 DefaultRouter. Viewsets are registered here as tasks are completed.
This file must never be modified to register v1 viewsets.
"""

from rest_framework.routers import DefaultRouter
from django.urls import path, include
from accounts.views.student import StudentViewSetV2          # Task 6
from courses.views.enrollment_v2 import EnrollmentViewSetV2  # Task 8
from courses.views.course_v2 import CourseViewSetV2, DepartmentViewSetV2  # Task 9 & Step 3
from quiz.views_v2 import QuizViewSetV2                      # Task 2.4

app_name = "v2"

router = DefaultRouter()

# Task 6
router.register(r"students", StudentViewSetV2, basename="v2-student")

# Task 8
router.register(r"enrollments", EnrollmentViewSetV2, basename="v2-enrollment")

# Task 9
router.register(r"courses", CourseViewSetV2, basename="v2-course")

# Task 2.4
router.register(r"(?P<course_code>[^/.]+)/quiz", QuizViewSetV2, basename="v2-quiz")

# Step 3
router.register(r"departments", DepartmentViewSetV2, basename="v2-department")

urlpatterns = router.urls
