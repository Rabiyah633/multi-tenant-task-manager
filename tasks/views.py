from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import  TaskSerializer , TaskStatusUpdateSerializer,TaskAssignmentSerializer
from .filters import TaskFilter
from core.permissions import TaskPermission, ProjectTaskCreationPermission
from core.policies import (
    task_base_queryset_for, can_create_task_under_project)



class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [ProjectTaskCreationPermission, TaskPermission]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TaskFilter

    def get_queryset(self):
        return task_base_queryset_for(self.request.user).select_related(
            'project', 'project__team', 'created_by', 'assigned_to'
        )

    def get_serializer_class(self):
        return TaskSerializer

    def perform_create(self, serializer):
        project = serializer.validated_data.get("project")
        
        if not can_create_task_under_project(self.request.user, project):
            raise PermissionDenied("You cannot create tasks for this project.")
        serializer.save(created_by=self.request.user)
    

 
 
    # ----custom actions ----
    @action(detail=True, methods=["patch"])
    def assign_user(self, request, pk=None):
        task = self.get_object()
        serializer = TaskAssignmentSerializer(instance=task, data=request.data,context=self.get_serializer_context(),partial=True)
        if serializer.is_valid():
            serializer.save() 
        else:
            return Response(serializer.errors, status=400)
        return Response(self.get_serializer(task).data, status=200)


    @action(detail=True, methods=["patch"])
    def update_status(self, request, pk=None):
        task = self.get_object()
        serializer = TaskStatusUpdateSerializer(
            instance=task, 
            data=request.data, 
            context=self.get_serializer_context(),
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
        else:
            return Response(serializer.errors, status=400)
        return Response(self.get_serializer(task).data, status=200)
    