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



