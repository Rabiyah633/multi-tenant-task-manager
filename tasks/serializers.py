
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from tasks.models import Task
from core.policies import can_create_task_under_project
from .validators import validate_title, validate_deadline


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
            'id','title', 'description', 'project', 'deadline', 'assigned_to'
        ]
    
    def validate_title(self, value):
            return validate_title(value)   
    
    def validate_deadline(self, value):
        return validate_deadline(value)
    
    def validate_project(self, value):
        if not value:
         raise ValidationError("Project is required.")
        
        request = self.context.get('request')
        if request and not can_create_task_under_project(request.user, value):
            raise serializers.ValidationError(
                "You cannot create tasks for this project."
            )
        
        return value
    
    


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




class EmployeeTaskSerializer(TaskReadSerializer):
    
    class Meta(TaskReadSerializer.Meta):
        fields = [
            'id', 'title', 'description', 'status', 'status_display',
            'project_name', 'created_by_name', 'deadline',
            'created_at', 'updated_at'
        ]



class TaskStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['status']
    
    def validate_status(self, value):
        if not value:
            raise serializers.ValidationError("Status is required.")

        instance = getattr(self, 'instance', None)
        if instance:
            current_status = instance.status
            if current_status == Task.Status.DONE and value == Task.Status.TODO:
                raise serializers.ValidationError("Cannot change status from 'Done' back to 'To Do'.")

        return value



class TaskAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['assigned_to']

    def validate_assigned_to(self, value):
        if value and not value.is_active:
            raise ValidationError("Cannot assign task to inactive user.")
        return value



class  TaskCustomActionResponseSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'status', 'status_display', 
            'assigned_to_name', 'updated_at'
        ]


