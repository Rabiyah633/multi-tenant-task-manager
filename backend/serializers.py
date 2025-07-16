from rest_framework import serializers
from .models import User, Team
from django.contrib.auth.password_validation import validate_password


class TeamSerializer(serializers.ModelSerializer):

  # Read-only fields that will be calculated automatically
  user_count = serializers.SerializerMethodField()
  active_users_count = serializers.SerializerMethodField() 
  #These are computed fields not present in the database but calculated from model methods (get_user_count, get_active_users)
  #SerializerMethodField means it will look for methods named get_<fieldname> in the class.


  class Meta:
    Model = Team
    fields = ['id', 'company_name', 'description', 'is_active','created_at', 'updated_at', 'user_count', 'active_users_count']
    read_only_fields = ['created_at', 'updated_at', 'user_count', 'active_users_count']

  def get_user_count(self,obj): #obj is the curent team instance being serialized
    return obj.get_user_count()
  
  def get_active_users_count(self, obj):
    return obj.get_active_users()


    #Field-level Validation
  def validate_company_name(self,value):
    if not value or len(value.strip())<2:
      raise serializers.ValidationError("Company name must be at least 2 characters long.")
    return value.strip()  # Return trimmed value

class UserSerializer(serializers.ModelSerilaiazer):

 team_name = serializers.charField(source='team.company_name', read_only=True)
 role_display = serializers.CharField(source='get_role_display', read_only=True) 
 

 class Meta:
    Model = User
    fields = ['id', 'username', 'email', 'team', 'role', 'joined_team_at', 'is_active', 'last_login', 'date_joined']
    read_only_fields = ['joined_team_at', 'last_login', 'date_joined']

 def validate_email(self, value):
        existing_user = User.objects.filter(email=value).first()
        if existing_user and existing_user != self.instance:
            raise serializers.ValidationError("A user with this email already exists.")
        return value

class UserCreateSerializer(serializers.ModelSerializer):
  password = serializers.charField(write_only=True, style={'input_type': 'password'},help_text="User's password (minimum 8 characters)")
  confirm_password = serializers.CharField(write_only=True, style={'input_type': 'password'},help_text="Confirm password")


  def validate_password(self, value):
    validate_password(value)  # uses Django's built-in validators (length, common words, etc.)
    return value


  # This ensures the password is strong enough according to Django’s rules.

  def validate(self, attrs):
    if attrs['password'] != attrs['confirm_password']:
      raise serializers.ValidationError("Passwords do not match.")
    return attrs
    
  def create(self, validated_data):
    validated_data.pop('password_confirm')  # remove extra field
    user = User.objects.create_user(
        username=validated_data['username'],
        email=validated_data['email'],
        password=validated_data['password'],  # this will be encrypted
        team=validated_data['team'],
        role=validated_data.get('role', 'employee'),
        first_name=validated_data.get('first_name', ''),
        last_name=validated_data.get('last_name', '')
    )
    return user

class UserUpdateSerializer(serializers.ModelSerializer):

  team_name = serializers.CharField(read_only = True,source = 'team.company_name')

  class Meta:
    model = User
    fields = ['username','email','team','firstname','lastname','team_name','role','is_active']

    def validate_username(self,value):
      existing_user = User.objects.filter(username = value).first()
      if existing_user and existing_user !=self.intance:
        raise serializers.ValidationError("A user with this username already exists.")
      return value