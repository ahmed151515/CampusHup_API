from rest_framework import permissions
from common.permissions.IsAdmin import IsAdmin
from common.permissions.IsFacultyOfCourse import IsFacultyOfCourse

class IsFacultyOrAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            IsAdmin().has_permission(request, view) or 
            IsFacultyOfCourse().has_permission(request, view)
        )
