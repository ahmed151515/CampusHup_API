# No duplication — direct imports from common.permissions.
from common.permissions import (  # noqa: F401
    IsFacultyOfCourse,
    IsEnroll,
    IsFacultyOrAdmin,
    DenyAll,
)
