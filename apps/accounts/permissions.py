"""
Permissions - Role-based access control
"""

from rest_framework import permissions
from django.contrib.auth.models import AnonymousUser


class IsSuperAdmin(permissions.BasePermission):
    """Allow only super admins"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'SUPER_ADMIN'


class IsSchoolOwner(permissions.BasePermission):
    """Allow only school owners"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'SCHOOL_OWNER'


class IsPrincipal(permissions.BasePermission):
    """Allow only principals"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'PRINCIPAL'


class IsAdmin(permissions.BasePermission):
    """Allow only admins"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'ADMIN'


class IsTeacher(permissions.BasePermission):
    """Allow only teachers"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'TEACHER'


class IsParent(permissions.BasePermission):
    """Allow only parents"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'PARENT'


class IsStudent(permissions.BasePermission):
    """Allow only students"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'STUDENT'


class IsStaffOrAdmin(permissions.BasePermission):
    """Allow staff and admin users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_staff or 
            request.user.role in ['SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN']
        )


class IsSchoolStaff(permissions.BasePermission):
    """Allow school staff (non-teachers)"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            'SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN'
        ]


class IsAcademicStaff(permissions.BasePermission):
    """Allow academic staff (teachers, principals)"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            'SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN', 'TEACHER'
        ]


class CanViewSchoolData(permissions.BasePermission):
    """Check if user can view school data"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Super admin can view all
        if request.user.role == 'SUPER_ADMIN':
            return True
        
        # Check school access
        school_id = request.GET.get('school_id') or request.data.get('school_id')
        if school_id:
            return request.user.can_access_school(school_id)
        
        return True


class CanManageSchoolData(permissions.BasePermission):
    """Check if user can manage school data"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Only staff can manage
        if request.user.role in ['SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN']:
            return True
        
        return False


class CanManageFinances(permissions.BasePermission):
    """Check if user can manage finances"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Only certain roles can manage finances
        if request.user.role in ['SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN']:
            return True
        
        return False


class CanViewReports(permissions.BasePermission):
    """Check if user can view reports"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if request.user.role in ['SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN', 'TEACHER']:
            return True
        
        return False


class CanViewStudentData(permissions.BasePermission):
    """Check if user can view student data"""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Parents can view their own children
        if request.user.role == 'PARENT':
            student_id = request.GET.get('student_id') or request.data.get('student_id')
            if student_id:
                from apps.students.models import Student
                try:
                    student = Student.objects.get(id=student_id)
                    return student.guardian and student.guardian.user == request.user
                except Student.DoesNotExist:
                    return False
            return True
        
        # Teachers and above can view
        return request.user.role in ['SUPER_ADMIN', 'SCHOOL_OWNER', 'PRINCIPAL', 'ADMIN', 'TEACHER']