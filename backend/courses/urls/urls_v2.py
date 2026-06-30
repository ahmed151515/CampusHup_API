from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_nested.routers import NestedDefaultRouter

from courses.views import (
    CourseViewSetV2,
    EnrollmentViewSetV2,
    CurriculumViewSet,
    CurriculumLevelViewSet,
    CourseSlotViewSet,
    CourseFacultyViewSetV2,
)

# ── Root router ──────────────────────────────────────────────────────────────
router = DefaultRouter()
router.register(r"curriculum", CurriculumViewSet, basename="v2-curriculum")
router.register(r"enrollments", EnrollmentViewSetV2, basename="v2-enrollment")
router.register(r"", CourseViewSetV2, basename="v2-course")

# ── Nested: curriculum/{curriculum_pk}/levels/ ───────────────────────────────
# lookup="curriculum" → router injects kwarg: curriculum_pk
levels_router = NestedDefaultRouter(router, r"curriculum", lookup="curriculum")
levels_router.register(r"levels", CurriculumLevelViewSet, basename="v2-level")

# ── Nested: curriculum/{curriculum_pk}/levels/{level_pk}/slots/ ──────────────
# lookup="level" → router injects kwarg: level_pk
slots_router = NestedDefaultRouter(levels_router, r"levels", lookup="level")
slots_router.register(r"slots", CourseSlotViewSet, basename="v2-slot")

# ── Nested: {course_pk}/faculty/ ─────────────────────────────────────────────
# lookup="course" → router injects kwarg: course_pk
faculty_router = NestedDefaultRouter(router, r"", lookup="course")
faculty_router.register(r"faculty", CourseFacultyViewSetV2, basename="v2-faculty")

urlpatterns = [
    path("", include(router.urls)),
    path("", include(levels_router.urls)),
    path("", include(slots_router.urls)),
    path("", include(faculty_router.urls)),
]
