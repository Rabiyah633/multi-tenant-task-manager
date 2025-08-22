
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from tasks.models import Task
from accounts.models import Role, User
from projects.models import Project
from core.policies import is_manager, is_employee, same_team
from .validators import validate_title, validate_deadline, validate_project, validate_status


class TaskReadSerializer(serializers.ModelSerializer):

    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    project_name = serializers.CharField(source='project.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'status_display',
            'project', 'project_name', 'created_by', 'created_by_name',
            'assigned_to', 'assigned_to_name', 'deadline',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_by', 'created_by_name', 'assigned_to_name',
            'project_name', 'status_display', 'created_at', 'updated_at'
        ]


class TaskCreateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Task
        fields = [
            'title', 'description', 'project', 'deadline'
        ]
    
    def validate_title(self, value):
            return validate_title(value)   
    
    def validate_deadline(self, value):
        return validate_deadline(value)
    
    def validate_project(self, value):
        return validate_project(value)
    


class TaskUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Task
        fields = [
            'title', 'description', 'deadline'
        ]
    
    def validate_title(self, value):
            return validate_title(value)
    
    def validate_deadline(self, value):
        return validate_deadline(value)


class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Task
        fields = ['status']
    
    def validate_status(self, value):
        return validate_status(value)


class TaskAssignmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Task
        fields = ['assigned_to']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        
        if request and hasattr(request, 'user') and is_manager(request.user):
            # Limit assignable users to employees from manager's team
            self.fields['assigned_to'].queryset = User.objects.filter(
                team=request.user.team,
                role=Role.EMPLOYEE,
                is_active=True
            ).select_related('team')
    
    def validate_assigned_to(self, value):
        """Validate the assignee."""
        request = self.context.get('request')
        if not request:
            raise ValidationError("Request context is required.")
        
        user = request.user
        
        # If assigning to someone (not None)
        if value:
            # Check if the assignee is active
            if not value.is_active:
                raise ValidationError("Cannot assign task to inactive user.")
            
            # For managers, ensure they're assigning within their team
            if is_manager(user):
                if not same_team(user, value.team):
                    raise ValidationError("You can only assign tasks to employees in your team.")
                
                if not is_employee(value):
                    raise ValidationError("You can only assign tasks to employees.")
        
        return value


class ManagerTaskSerializer(TaskReadSerializer):
    """
    Extended serializer for managers with additional fields and functionality.
    Managers can see more details and have different validation rules.
    """
    team_name = serializers.CharField(source='project.team.name', read_only=True)
    assignable_users = serializers.SerializerMethodField()
    
    class Meta(TaskReadSerializer.Meta):
        fields = TaskReadSerializer.Meta.fields + [
            'team_name', 'assignable_users'
        ]
    
    def get_assignable_users(self, obj):
        """Get list of users this manager can assign the task to."""
        request = self.context.get('request')
        if not request or not is_manager(request.user):
            return []
        
        # Get employees from manager's team
        assignable_users = User.objects.filter(
            team=request.user.team,
            role=Role.EMPLOYEE,
            is_active=True
        ).values('id', 'first_name', 'last_name', 'email')
        
        return list(assignable_users)


class EmployeeTaskSerializer(TaskReadSerializer):
    """
    Simplified serializer for employees.
    Shows only what employees need to see.
    """
    
    class Meta(TaskReadSerializer.Meta):
        fields = [
            'id', 'title', 'description', 'status', 'status_display',
            'project_name', 'created_by_name', 'deadline',
            'created_at', 'updated_at'
        ]


# Main serializer that adapts based on context
class TaskSerializer(serializers.ModelSerializer):
    """
    Main task serializer that adapts based on the operation and user role.
    This is a factory-like serializer that delegates to specific serializers.
    """
    
    def __new__(cls, instance=None, data=None, context=None, **kwargs):
        """
        Factory method to return appropriate serializer based on context.
        """
        if not context:
            # Fallback to basic serializer if no context
            return TaskReadSerializer(instance=instance, data=data, **kwargs)
        
        request = context.get('request')
        view = context.get('view')
        
        if not request or not hasattr(request, 'user'):
            return TaskReadSerializer(instance=instance, data=data, context=context, **kwargs)
        
        user = request.user
        
        # Determine which serializer to use based on action and role
        if view and hasattr(view, 'action'):
            action = view.action
            
            # For creation
            if action == 'create':
                return TaskCreateSerializer(instance=instance, data=data, context=context, **kwargs)
            
            # For updates
            elif action in ['update', 'partial_update']:
                return TaskUpdateSerializer(instance=instance, data=data, context=context, **kwargs)
            
            # For status updates
            elif action == 'update_status':
                return TaskStatusUpdateSerializer(instance=instance, data=data, context=context, **kwargs)
            
            # For assignments
            elif action == 'assign_user':
                return TaskAssignmentSerializer(instance=instance, data=data, context=context, **kwargs)
        
        # For read operations, choose based on role
        if is_manager(user):
            return ManagerTaskSerializer(instance=instance, data=data, context=context, **kwargs)
        elif is_employee(user):
            return EmployeeTaskSerializer(instance=instance, data=data, context=context, **kwargs)
        else:
            # Admin or other roles get full read serializer
            return TaskReadSerializer(instance=instance, data=data, context=context, **kwargs)
    
    class Meta:
        model = Task
        fields = '__all__'  # This won't be used due to __new__ method