from .student import StudentViewSet, StudentViewSetV2
from .faculty import FacultyViewSet
from .me import me
from .department import DepartmentViewSet
from .auth import AuthViewSet

__all__ = [
    "StudentViewSet",
    "FacultyViewSet",
    "me",
    "DepartmentViewSet",
    "AuthViewSet",
    "StudentViewSetV2",
]
