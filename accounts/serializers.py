from rest_framework import serializers
from .models import User, Team
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.db import IntegrityError
from django.contrib.auth.password_validation import validate_password
from .validators import validate_email, validate_username
from .utils import generate_temporary_password , send_welcome_email


class ManagerRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    username = serializers.CharField(max_length=30,validators=[validate_username])
    email = serializers.EmailField(validators=[validate_email])
    
    class Meta:
        model = User
        fields = ('id','username', 'email', 'password', 'first_name', 'last_name','team')
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        validated_data['role'] = 'manager'
        user = User(**validated_data)
        user.set_password(password)

        try:
            user.save()
        except IntegrityError as e:
            error_msg = str(e).lower()
            if 'unique_manager_per_team' in error_msg:
                raise serializers.ValidationError({
                    'non_field_errors': ['This user is already managing another team.']
                })
            else:
                raise serializers.ValidationError({
                    'non_field_errors': ['Database constraint violation occurred.']
                })

        return user



class EmployeeRegistrationSerializer(serializers.Serializer):
    employees = serializers.ListField(child=serializers.DictField(),write_only=True)

    def validate_employees(self, value):
        """Ensure the list is not empty and apply per-employee validation."""
        if not value:
            raise serializers.ValidationError("Employee list cannot be empty.")

        for employee in value:
            username = employee.get("username")
            email = employee.get("email")

            if not username:
                raise serializers.ValidationError("Username is required for all employees.")
            if not email:
                raise serializers.ValidationError("Email is required for all employees.")

            # Use your existing validators
            validate_username(username)
            validate_email(email)

        return value

    def create(self, validated_data):
        """Create multiple employees under the manager's team."""
        manager = self.context["request"].user
        employees_data = validated_data["employees"]
        created_employees = []

        for employee_data in employees_data:
            try:
                # Enforce role and team assignment
                employee_data["role"] = "employee"
                employee_data["team"] = manager.team

                # Generate and set password
                temporary_password = generate_temporary_password()
                employee = User(**employee_data)
                employee.set_password(temporary_password)
                employee.save()

                # Send welcome email
                send_welcome_email(employee, temporary_password)

                # Attach temp password to object (not DB)
                employee.temporary_password = temporary_password
                created_employees.append(employee)

            except IntegrityError as e:
                # In case validators missed a race condition
                raise serializers.ValidationError({
                    "non_field_errors": ["A database integrity error occurred.", str(e)]
                })

        return created_employees




class UserLoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # data in  payload
        token['user_id'] = user.id
        token['role'] = user.role
        token['is_active'] = user.is_active
        return token
    
    def validate(self, attrs):
        data = super().validate(attrs)
        data.update({
            'message': 'Login successful',
        })
        return data



