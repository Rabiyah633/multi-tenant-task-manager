from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.exceptions import ValidationError
from teams.models import  Team
from core.permissions import  IsManager
from .serializers import  TeamSerializer



class TeamViewSet(viewsets.ModelViewSet):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsManager]


    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'team') and user.team:
            return Team.objects.filter(id=user.team.id)
        return Team.objects.none()

    def create(self, request, *args, **kwargs):
        if hasattr(request.user, 'team') and request.user.team:
            raise ValidationError("You already belong to a team. Each manager can only create one team.")
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create team and assign manager to it
        team = serializer.save(created_by=request.user)
        request.user.team = team
        request.user.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)



    def destroy(self, request, *args, **kwargs):
        team = self.get_object()
        
        if team != request.user.team:
            raise PermissionDenied("You can only delete your own team.")
        
        # Business rule: Cannot delete team with employees
        employee_count = team.users.filter(role='employee').count()
        if employee_count > 0:
            return Response({
                'detail': f"Cannot delete team '{team.company_name}'. The team has {employee_count} employee(s). Please reassign or remove employees first."
            }, status=status.HTTP_400_BAD_REQUEST)
        
        team_name = team.company_name
        
        # Clear manager's team reference before deletion
        request.user.team = None
        request.user.save()
        
        # Delete the team
        team.delete()
        
        return Response({
            'detail': f"Team '{team_name}' has been deleted successfully."
        }, status=status.HTTP_200_OK)
    
    def update(self, request, *args, **kwargs):
        """Manager can only update their own team"""
        team = self.get_object()
        if team != request.user.team:
            raise PermissionDenied("You can only update your own team.")
        
        return super().update(request, *args, **kwargs)
    
    def partial_update(self, request, *args, **kwargs):
        """Manager can only partially update their own team"""
        team = self.get_object()
        if team != request.user.team:
            raise PermissionDenied("You can only update your own team.")