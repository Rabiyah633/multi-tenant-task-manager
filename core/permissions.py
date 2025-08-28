from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.authentication import JWTAuthentication
from accounts.models import User
from core.policies import (
    is_system_admin, is_app_admin, is_manager, is_employee,
    can_view_task, can_delete_task,can_update_task,
    can_assign_task, can_update_task_status
)

class IsSystemOrAppAdminJWT(BasePermission):
    def has_permission(self, request, view):
        auth = JWTAuthentication()
        try:
            _, validated_token = auth.authenticate(request)
        except Exception:
            return False

        # Check both system admin (superuser) and app admin roles
        return validated_token.get("is_superuser", False) or validated_token.get("role") == "admin"


class IsManager(BasePermission):
    def has_permission(self, request, view):
        auth = JWTAuthentication()
        try:
            _, validated_token = auth.authenticate(request)
        except Exception:
            return False

        return validated_token.get("role") == "manager"


class IsEmployee(BasePermission):
    def has_permission(self, request, view):
        auth = JWTAuthentication()
        try:
            _, validated_token = auth.authenticate(request)
        except Exception:
            return False

        return validated_token.get("role") == "employee"

    

class TaskPermission(BasePermission):
    
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        
        if view.action == 'create':
            return is_manager(request.user) or is_system_admin(request.user)
        
        return True
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Handle different actions
        if view.action in ['retrieve' ,'list']:
            return can_view_task(user, obj)
        
        elif view.action == 'destroy':
            return can_delete_task(user, obj)
        
        elif view.action in ['update','partial_update']:
            return can_update_task(user, obj)
        
        elif view.action == 'assign_user':
            assignee_id = request.data.get('assigned_to')
            assignee = None
            if assignee_id:
                try:
                    assignee = User.objects.get(id=assignee_id)
                except User.DoesNotExist:
                    return False
            
            return can_assign_task(user, obj, assignee)
        
        elif view.action == 'update_status':
            return can_update_task_status(user, obj)
        

        
        
        # Default deny for unknown actions
        return False
    
