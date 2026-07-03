from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only admin users can access this endpoint"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'admin'
        )


class IsTeacher(BasePermission):
    """Only teacher users"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'teacher'
        )


class IsStudent(BasePermission):
    """Only student users"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == 'student'
        )


class IsTeacherOrAdmin(BasePermission):
    """Teachers and admins"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in ['teacher', 'admin']
        )


class IsOwnerOrAdmin(BasePermission):
    """Object owner or admin"""
    def has_object_permission(self, request, view, obj):
        if request.user.role == 'admin':
            return True
        return obj == request.user or getattr(obj, 'user', None) == request.user
    
class IsOwnerOrTeacher(BasePermission):
    """Attempt owner or teacher/admin can view results"""
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('teacher', 'admin'):
            return True
        return obj.student == request.user