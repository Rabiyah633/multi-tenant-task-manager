from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from django.db import transaction
from django.db import IntegrityError
from accounts.serializers import ManagerRegistrationSerializer,EmployeeRegistrationSerializer, UserLoginSerializer
from core.permissions import  IsManager , IsEmployee



class ManagerRegisterView(APIView):

    def post(self, request):
        serializer = ManagerRegistrationSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        # Return simple success response - renderer will wrap it
        return Response({
            'message': 'Manager registered successfully',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'team': user.team.company_name if user.team else None,
                'role': user.get_role_display()
            }
        }, status=status.HTTP_201_CREATED)




class EmployeeRegistrationView(APIView):

    permission_classes = [IsManager]
    
    def post(self, request):        
        # Check if manager has a team
        if not hasattr(request.user, 'team') or not request.user.team:
            return Response({
                'error': 'Manager must be assigned to a team first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = EmployeeRegistrationSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            employees = serializer.save()
        
         # Prepare response data
        employees_data = [{
            'id': employee.id,
            'username': employee.username,
            'email': employee.email,
            'temporary_password': getattr(employee, "temporary_password", None),
            'team': employee.team.company_name if employee.team else None,
            'role': employee.get_role_display()
        } for employee in employees]
        
        # Return simple success response
        return Response({
            'message': f'{len(employees)} employee(s) registered successfully',
            'employees': employees_data
        }, status=status.HTTP_201_CREATED)





class PasswordChangeView(APIView):
    
    permission_classes = [IsEmployee]
    def post(self, request):
        current_password = request.data.get('current_password')
        new_password = request.data.get('new_password')
        
        # Check current password
        if not request.user.check_password(current_password):
            return Response({'error': 'Wrong current password'}, status=400)
        
        # Set new password
        request.user.set_password(new_password)
        request.user.save()
        
        return Response({'message': 'Password changed'})



class UserLogin(TokenObtainPairView):
    serializer_class = UserLoginSerializer



class UserLogoutView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
                return Response({
                    'message': 'Logout successful'
                }, status=status.HTTP_200_OK)
            else:
                return Response({
                    'error': 'Refresh token required'
                }, status=status.HTTP_400_BAD_REQUEST)
        except Exception:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)