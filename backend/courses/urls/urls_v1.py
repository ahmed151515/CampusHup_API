from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from courses.views import (
    CourseViewSet,
    EnrollmentViewSet,
    CurriculumViewSet,
    CurriculumLevelViewSet,
    CourseSlotViewSet,
    CourseFacultyViewSet,
)

router = DefaultRouter()
router.register(r"curriculum", CurriculumViewSet, basename="curriculum")
router.register(r"enrollments", EnrollmentViewSet, basename="enrollment")
router.register(r"", CourseViewSet, basename="course")

levels_router = NestedDefaultRouter(router, r"curriculum", lookup="curriculum")
levels_router.register(r"levels", CurriculumLevelViewSet, basename="level")

slots_router = NestedDefaultRouter(levels_router, r"levels", lookup="level")
slots_router.register(r"slots", CourseSlotViewSet, basename="slot")

faculty_router = NestedDefaultRouter(router, r"", lookup="course")
faculty_router.register(r"faculty", CourseFacultyViewSet, basename="faculty")

urlpatterns = [
    path("", include(router.urls)),
    path("", include(levels_router.urls)),
    path("", include(slots_router.urls)),
    path("", include(faculty_router.urls)),
]
