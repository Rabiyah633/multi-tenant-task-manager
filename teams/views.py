from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from teams.models import  Team
from core.permissions import  IsManager
from .serializers import  TeamSerializer



class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsManager]

    def perform_create(self, serializer):
        team = serializer.save(created_by=self.request.user)
        self.request.user.team = team
        self.request.user.save()

    def destroy(self, request, *args, **kwargs):
        
        team = self.get_object()
        
        # Check if this is manager's own team (superuser can delete any team)
        if not request.user.is_superuser and team != request.user.team:
            raise PermissionDenied("You can only delete your own team.")
        
        team_name = team.company_name  
        
        # Additional check: Prevent deletion if team has employees
        team_employees = team.users.filter(role='employee').count()  
        if team_employees > 0:
            return Response({
                'error': f"Cannot delete team '{team_name}'. The team has {team_employees} employee(s). Please reassign or remove employees first."
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # If manager is deleting their own team, clear their team reference
        if not request.user.is_superuser and team == request.user.team:
            request.user.team = None
            request.user.save()
        
        # Delete the team
        self.perform_destroy(team)
        
        return Response({
            'message': f"The team '{team_name}' has been deleted successfully."
        }, status=status.HTTP_200_OK)