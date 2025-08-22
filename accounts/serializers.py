from rest_framework import serializers
from .models import User, Team
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .utils import generate_temporary_password , send_welcome_email



class ManagerRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('id','username', 'email', 'password', 'first_name', 'last_name','team')
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        validated_data['role'] = 'manager'
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class EmployeeRegistrationSerializer(serializers.Serializer):
    employees = serializers.ListField(
        child=serializers.DictField(), 
        write_only=True
    )
    
    def validate_employees(self, value):
        # Check if list is not empty
        if not value:
            raise serializers.ValidationError("Employee list cannot be empty.")
        
        # Validate each employee data
        for employee in value:
            if not employee.get('username'):
                raise serializers.ValidationError("Username is required for all employees.")
            if not employee.get('email'):
                raise serializers.ValidationError("Email is required for all employees.")
        
        return value
    
    def create(self, validated_data):
        manager = self.context['request'].user
        employees_data = validated_data['employees']
        created_employees = []
        
        for employee_data in employees_data:
            # Set role as 'employee' and team as manager's team
            employee_data['role'] = 'employee'
            employee_data['team'] = manager.team

            temporary_password = generate_temporary_password()
            
            #password = employee_data.pop('password')
            employee = User(**employee_data)
            employee.set_password(temporary_password)
            employee.save()

            send_welcome_email(employee, temporary_password)

            # Store temp password for manager reference (not in database)
            employee.temporary_password = temporary_password
            created_employees.append(employee)
        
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





class EmployeeReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "is_active", "team", "role"]
        depth = 1   # optional: expands team object instead of just team ID
