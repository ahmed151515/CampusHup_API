from .course import CourseViewSet
from .enrollment import EnrollmentViewSet
from .curriculum import CurriculumViewSet, CurriculumLevelViewSet, CourseSlotViewSet
from .course_faculty import CourseFacultyViewSet

__all__ = [
    "CourseViewSet",
    "EnrollmentViewSet",
    "CurriculumViewSet",
    "CurriculumLevelViewSet",
    "CourseSlotViewSet",
    "CourseFacultyViewSet",
]
