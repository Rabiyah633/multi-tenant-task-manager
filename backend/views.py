
from rest_framework_simplejwt.views import TokenObtainPairView # view for generating access and refresh tokens
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer #for validating token requests
from rest_framework_simplejwt.tokens import RefreshToken # A class for handling refresh tokens.
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken


from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView #A base class for creating custom API views


from .models import Team,User
from .serializers import TeamSerializer,UserSerializer, UserCreateSerializer, UserUpdateSerializer
from .permissions import IsAdmin, IsManager, IsEmployee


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
    permission_classes = [IsAuthenticated] # Require authentication for all actions


    def get_permissions(self): #Overrides the default permission logic to vary by action.
       if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated, IsAdmin]
       else:
            permission_classes = [IsAuthenticated, IsManager]
       return [permission() for permission in permission_classes]


    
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
    permission_classes = [IsAuthenticated]  # Require authentication for all actions


    def get_serializer_class(self):
      if self.action == 'create':
        return UserCreateSerializer
      elif self.action in ['update', 'partial_update']:
        return UserUpdateSerializer
      return UserSerializer  # Default serializer for list, retrieve, etc.
    
    def get_permissions(self):
            if self.action in ['create', 'update', 'partial_update', 'destroy']:
                # Only Admin can create/update/delete users
                permission_classes = [IsAuthenticated, IsAdmin]
            elif self.action == 'list':
                # Admin and Manager can list all users
                permission_classes = [IsAuthenticated, IsAdmin | IsManager]
            else:
                # Everyone can view their own profile (add object-level permission)
                permission_classes = [IsAuthenticated]
            
            return [permission() for permission in permission_classes]

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['username'] = self.user.username
        data['role'] = self.user.role  # Inject role into token

        return data
    
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer

class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": f"{request.user.username} was logged out successfully."},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

# class AdminOnlyView(APIView):
#     """
#     Example view that requires admin permissions.
#     """
#     permission_classes = [IsAuthenticated , IsAdmin]  # Use the custom IsAdmin permission

#     def get(self, request):
#         return Response({"message": "Hello, Admin!"})