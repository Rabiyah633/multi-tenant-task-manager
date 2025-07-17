
from rest_framework_simplejwt.views import TokenObtainPairView # view for generating access and refresh tokens

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView #A base class for creating custom API views


from .models import Team,User
from .serializers import TeamSerializer,UserSerializer



# Create your views here.

class TeamViewSet(viewsets.ModelViewSet):
    
    """
    ViewSet for managing Teams.
    
    Provides CRUD operations for teams:
    - GET /api/teams/ - List all teams
    - POST /api/teams/ - Create new team
    - GET /api/teams/{id}/ - Get specific team
    - PUT /api/teams/{id}/ - Update team
    - DELETE /api/teams/{id}/ - Delete team
    """
    queryset = Team.objects.all() # Get all teams
    serializer_class =TeamSerializer # Use the TeamSerializer for serialization
    # This will automatically handle list, create, retrieve, update, and destroy actions



    
class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing Users.
    
    Provides CRUD operations for users:
    - GET /api/users/ - List all users
    - POST /api/users/ - Create new user
    - GET /api/users/{id}/ - Get specific user
    - PUT /api/users/{id}/ - Update user
    - DELETE /api/users/{id}/ - Delete user
    """


    queryset = User.objects.all() # Get all users
    serializer_class = UserSerializer # Use the UserSerializer for serialization