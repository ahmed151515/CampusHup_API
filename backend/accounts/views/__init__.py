from .student import StudentViewSet, StudentViewSetV2
from .faculty import FacultyViewSet
from .me import me
from .department import DepartmentViewSet

__all__ = [
    "StudentViewSet",
    "FacultyViewSet",
    "me",
    "DepartmentViewSet",
    "StudentViewSetV2",
]
