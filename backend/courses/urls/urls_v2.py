from django.urls import path, include
from rest_framework.routers import DefaultRouter
from courses.views import CourseViewSetV2, EnrollmentViewSetV2

router = DefaultRouter()
router.register(r"enrollments", EnrollmentViewSetV2, basename="v2-enrollment")
router.register(r"", CourseViewSetV2, basename="v2-course")

urlpatterns = [
    path("", include(router.urls)),
]
