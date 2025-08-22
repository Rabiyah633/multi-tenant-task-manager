from rest_framework.permissions import BasePermission, SAFE_METHODS
from accounts.models import Role
from core.policies import (
    is_system_admin, is_app_admin, is_manager, is_employee,
    can_view_task, can_create_task_under_project, can_delete_task,can_update_task,
    can_assign_task, can_update_task_status
)

class IsSystemOrAppAdmin(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return is_system_admin(request.user) or is_app_admin(request.user)

class IsManager(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return is_manager(request.user)


class IsEmployee(BasePermission):
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        return is_employee(request.user)

    





class TaskPermission(BasePermission):
    """
    Custom permission class for Task operations.
    Integrates with policy functions for consistent permission checking.
    """
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        return True
    
    def has_object_permission(self, request, view, obj):
        "Check object-level permissions for tasks."
        user = request.user
        
        # Handle different actions
        if view.action == 'retrieve' or view.action == 'list':
            return can_view_task(user, obj)
        
        elif view.action == 'destroy':
            return can_delete_task(user, obj)
        
        elif view.action == 'update' or view.action == 'partial_update':
            return can_update_task(user, obj)
        
        elif view.action == 'assign_user':
            return can_update_task(user, obj)
        
        elif view.action == 'update_status':
            return can_update_task_status(user, obj)
        
        # Default deny for unknown actions
        return False


class ProjectTaskCreationPermission(BasePermission):
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        if view.action == 'create':
            # We'll validate the specific project in the view
            # Here we just ensure user has potential to create tasks
            return is_system_admin(request.user) or is_app_admin(request.user) or is_manager(request.user)
        
        return True
    
