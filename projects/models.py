from django.db import models
from accounts.models import Team, User


class Project(models.Model):
    name = models.CharField(max_length=100,help_text="Name of the project")
    description = models.TextField(blank=True, null=True, help_text="Description of the project")
    team = models.ForeignKey(Team, related_name='projects', on_delete=models.CASCADE, help_text="Team managing the project")
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, related_name='created_projects', on_delete=models.SET_NULL, null=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True, help_text="Indicates if the project is currently active")


