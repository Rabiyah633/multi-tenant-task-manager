from rest_framework import serializers
from .models import User

def validate_email(value):
    """Ensure email is unique"""
    if User.objects.filter(email=value).exists():
        raise serializers.ValidationError("A user with this email already exists.")
    return value

def validate_username(value):
    """Ensure username is unique"""
    if User.objects.filter(username=value).exists():
        raise serializers.ValidationError("A user with this username already exists.")
    return value
