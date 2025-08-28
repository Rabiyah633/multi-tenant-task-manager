from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAdminUser
from .models import Project
from .serializers import ProjectSerializer
from .filters import  ProjectFilter
from core.permissions import IsManager




from rest_framework.permissions import IsAdminUser

class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminUser | IsManager]
    serializer_class = ProjectSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProjectFilter


    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Project.objects.all()
        if hasattr(user, 'team') and user.team:
            return Project.objects.filter(team=user.team)
        return Project.objects.none()


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        project = serializer.save(team=request.user.team, created_by=request.user)
        out = self.get_serializer(project)
        return Response(out.data, status=status.HTTP_201_CREATED)


    def destroy(self, request, *args, **kwargs):
        project = self.get_object()
        
        # Business rule: Cannot delete project with tasks
        task_count = project.tasks.count()
        if task_count > 0:
            return Response(
                {"detail": f'Cannot delete project "{project.name}". It has {task_count} task(s).'},
                status=status.HTTP_409_CONFLICT
            )

        project.delete()
        return Response(
            {"detail": f'Project "{project.name}" deleted successfully.'}, 
            status=200
        )



