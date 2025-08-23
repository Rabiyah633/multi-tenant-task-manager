from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import  (TaskStatusUpdateSerializer,TaskAssignmentSerializer,
    EmployeeTaskSerializer, TaskReadSerializer, TaskCustomActionResponseSerializer)
from .serializers import TaskCreateSerializer, TaskUpdateSerializer, TaskReadSerializer
from .filters import TaskFilter
from core.permissions import TaskPermission
from core.policies import (
    task_base_queryset_for, can_create_task_under_project,is_manager, is_employee,)



class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [TaskPermission]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TaskFilter

    def get_queryset(self):
        return task_base_queryset_for(self.request.user).select_related(
            'project', 'project__team', 'created_by', 'assigned_to'
        )

    def get_serializer_class(self):

        # Action-based serializer selection
        if self.action == 'create':
            return TaskCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return TaskUpdateSerializer
        elif self.action == 'update_status':
            return TaskStatusUpdateSerializer
        elif self.action == 'assign_user':
            return TaskAssignmentSerializer
        else:
            # For list/retrieve operations
            user = self.request.user if hasattr(self.request, 'user') else None
            
            if user and is_employee(user):
                return EmployeeTaskSerializer
            else:
                # Admin or manager
                return TaskReadSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    

 

    # ----custom actions ----
    @action(detail=True, methods=["patch"])
    def assign_user(self, request, pk=None):
        task = self.get_object()
        serializer = self.get_serializer(instance=task, data=request.data,partial=True)
        if serializer.is_valid():
            serializer.save()
            response_serializer =  TaskCustomActionResponseSerializer(task,context=self.get_serializer_context())
            return Response(response_serializer.data, status=200)
        else:
             return Response(serializer.errors, status=400)


    @action(detail=True, methods=["patch"])
    def update_status(self, request, pk=None):
        task = self.get_object()
        serializer = self.get_serializer(instance=task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            response_serializer =  TaskCustomActionResponseSerializer(task,context=self.get_serializer_context())
            return Response(response_serializer.data, status=200)
        else:
             return Response(serializer.errors, status=400)
    