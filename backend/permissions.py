from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Custom permission to only allow access to admin users.
    """
    def has_permission(self, request, view):
        return request.user and request.user.role =='admin'
    
class IsManager(BasePermission):
    """Custom permission to only allow access to manager users.
    """
    def has_permission(self,request,view):
        return request.view and request.user.role == 'manager'
    
class IsEmployee(BasePermission):
    """Custom permission to only allow access to employee users.
    """
    def has_permission(self, request, view):
        return request.user and request.user.role == 'employee'