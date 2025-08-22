from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import ProjectSerializer
from .filters import  ProjectFilter
from core.permissions import IsManager
from core.policies import (can_create_project_in_team, can_modify_project)




class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsManager]
    serializer_class = ProjectSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProjectFilter



    def update(self, request, *args, **kwargs):
        project = self.get_object()
        if not can_modify_project(request.user, project):
            raise PermissionDenied("You can only update projects from your team or you must be admin.")
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        project = self.get_object()
        if not can_modify_project(request.user, project):
            raise PermissionDenied("You can only update projects from your team or you must be admin.")
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        if not can_modify_project(request.user, project):
            raise PermissionDenied("You can only delete projects from your team or you must be admin.")

        # business rule still here for now (will move later)
        task_count = project.tasks.count()
        if task_count > 0:
            return Response(
                {"detail": f'Cannot delete project "{project.name}". It has {task_count} task(s).'},
                status=status.HTTP_409_CONFLICT
            )

        project.delete()
        return Response({"detail": f'Project "{project.name}" deleted successfully.'}, status=200)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # If manager, force to their own team; if admin/superuser, allow provided team
        team = serializer.validated_data.get("team") or getattr(request.user, "team", None)
        if not can_create_project_in_team(request.user, team):
            raise PermissionDenied("You are not allowed to create a project in this team.")

        project = serializer.save(team=team, created_by=request.user)
        # Return fresh data
        out = self.get_serializer(project)
        return Response(out.data, status=status.HTTP_201_CREATED)






