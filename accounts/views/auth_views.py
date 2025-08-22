from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.views import APIView
from django.db import IntegrityError
from accounts.serializers import ManagerRegistrationSerializer,EmployeeRegistrationSerializer, UserLoginSerializer
from core.permissions import  IsManager , IsEmployee



class ManagerRegisterView(APIView):

    def post(self, request):
        serializer = ManagerRegistrationSerializer(data=request.data)

        try:
            if serializer.is_valid():
                user = serializer.save()
                return Response({
                    'message': 'User registered successfully',
                    'user': {
                        'username': user.username,
                        'email': user.email,
                        'team': user.team.company_name if user.team else None, 
                        'role': user.get_role_display()
                    }
                }, status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except IntegrityError as e:
                if 'unique_manager_per_team' in str(e):
                    return Response({
                        'error': 'This team already has a manager! Only one manager allowed per team.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                
                elif 'email' in str(e) or 'username' in str(e):
                    return Response({
                        'error': 'A user with this email or username already exists.'
                    }, status=status.HTTP_400_BAD_REQUEST)
                else:
                    return Response({
                        'error': 'Something went wrong with the database.'
                    }, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            print(f"Error during user registration: {e}")
            return Response({
                'error': 'Something went wrong during registration.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class EmployeeRegistrationView(APIView):

    permission_classes = [IsManager]
    
    def post(self, request):        
        # Check if manager has a team
        if not request.user.team:
            return Response({
                'error': 'Manager must be assigned to a team first.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = EmployeeRegistrationSerializer(data=request.data, context={'request': request})
        
        try:
            if serializer.is_valid():
                employees = serializer.save()

                # Collect employee data into a list
                employees_data = []
                for employee in employees:
                    employees_data.append({
                        'username': employee.username,
                        'email': employee.email,
                        'temporary_password': getattr(employee, "temporary_password", None),  # avoid crash if missing
                        'team': employee.team.company_name if employee.team else None,
                        'role': employee.get_role_display()
                    })
                
                return Response({
                    'message': f'{len(employees)} employees registered successfully',
                    'employees': employees_data
                }, status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
                
        except IntegrityError as e:
            if 'email' in str(e) or 'username' in str(e):
                return Response({
                    'error': 'One or more employees have duplicate email or username.'
                }, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({
                    'error': 'Something went wrong with the database.'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except Exception as e:
            print(f"Error during employee registration: {e}")
            return Response({
                'error': 'Something went wrong during employee registration.'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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