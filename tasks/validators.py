from rest_framework.exceptions import ValidationError
from django.utils import timezone
from .models import Task

def validate_title(value: str) -> str:
    if not value or not value.strip():
        raise ValidationError("Title cannot be empty.")

    if len(value.strip()) < 3:
        raise ValidationError("Title must be at least 3 characters long.")

    return value.strip()


def validate_deadline(value):
    if value and value < timezone.now():
        raise ValidationError("Deadline cannot be in the past.")
    return value


def validate_project(value):
    if not value:
        raise ValidationError("Project is required.")
    return value



def validate_status(self, value):
        if not value:
            raise ValidationError("Status is required.")
        
        instance = getattr(self, 'instance', None)
        if instance:
            current_status = instance.status

            if current_status == Task.Status.DONE and value == Task.Status.TODO:
                raise ValidationError("Cannot change status from 'Done' back to 'To Do'.")
        
        return value