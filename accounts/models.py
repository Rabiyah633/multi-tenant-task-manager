from django.db import models
from django.contrib.auth.models import AbstractUser
from teams.models import Team

class Role(models.TextChoices):
    ADMIN = 'admin', 'Admin'
    MANAGER = 'manager', 'Manager'
    EMPLOYEE = 'employee', 'Employee' 


class User(AbstractUser):
 
  # Link user to a team (many users can belong to one team)
 team = models.ForeignKey(Team,related_name = 'users',on_delete=models.SET_NULL, null=True, blank=True)

 role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE, help_text="Role of the user in the team")

  # Track when user joined the team
 joined_team_at = models.DateTimeField(auto_now_add=True)
  
  # Override email field to be unique
 email = models.EmailField(unique=True,help_text="User's email address (must be unique)")

 class Meta:
    ordering = ['team__company_name','role','username']  
    constraints = [
            models.UniqueConstraint(
                fields=['team', 'role'],
                condition=models.Q(role='manager') & models.Q(team__isnull=False),
                name='unique_manager_per_team'
            )
        ]
  

  

