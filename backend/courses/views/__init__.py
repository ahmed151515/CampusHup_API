from .course import CourseViewSet
from .enrollment_v2 import EnrollmentViewSetV2
from .course_v2 import CourseViewSetV2
from .curriculum import CurriculumViewSet, CurriculumLevelViewSet, CourseSlotViewSet
from .course_faculty_v2 import CourseFacultyViewSetV2

__all__ = [
    "CourseViewSet",
    "EnrollmentViewSetV2",
    "CourseViewSetV2",
    "CurriculumViewSet",
    "CurriculumLevelViewSet",
    "CourseSlotViewSet",
    "CourseFacultyViewSetV2",
]
