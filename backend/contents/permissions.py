"""
Permissions for the contents app.

IsFacultyOfCourse  – faculty assigned to this course (write operations)
IsEnroll           – student enrolled in this course (read operations)

Both reuse the same logic as attendances.permissions so the same
permission classes are kept in sync without duplication.
"""

from common.permissions import (
    IsFacultyOfCourse,
    IsEnroll,
    IsAdmin,
    IsFacultyOrAdmin,
)  # noqa: F401
from rest_framework import permissions


class IsFacultyOrAdminOrEnroll(permissions.BasePermission):
    def has_permission(self, request, view):

        return (
            IsAdmin().has_permission(request, view)
            or IsFacultyOfCourse().has_permission(request, view)
            or IsEnroll().has_permission(request, view)
        )
