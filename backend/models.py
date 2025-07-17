from django.db import models
from django.contrib.auth.models import AbstractUser


class Team(models.Model):
  company_name= models.CharField(max_length = 25 , unique=False, help_text="Name of the company/team")
  description = models.TextField(max_length=100,blank =True,null = True, help_text="Description of the company/team")
  created_at = models.DateTimeField(auto_now_add=True) # set on creation only
  updated_at = models.DateTimeField(auto_now=True) # updates every save
  is_active = models.BooleanField(default = True)

  class Meta:
   ordering = ['company_name']  # Ordering by company name alphabetically as field is char field
   verbose_name = 'Team'  # human-readable names used in the Django Admin panel
   verbose_name_plural = 'Teams'
  

class Role(models.TextChoices):
    ADMIN = 'admin', 'Admin'
    MANAGER = 'manager', 'Manager'
    EMPLOYEE = 'employee', 'Employee' 

class User(AbstractUser):
 
  # Link user to a team (many users can belong to one team)
 team = models.ForeignKey(Team,related_name = 'users',on_delete=models.CASCADE)

 role = models.CharField(max_length=20, choices=Role.choices, default=Role.EMPLOYEE, help_text="Role of the user in the team")

  # Track when user joined the team
 joined_team_at = models.DateTimeField(auto_now_add=True)
  
  # Override the default fields if needed
 email = models.EmailField(unique=True,help_text="User's email address (must be unique)")

 groups = None
 user_permissions = None

 class Meta:
    ordering = ['team__company_name','role','username']  
    verbose_name = 'User'  
    verbose_name_plural = 'Users'
  
 def __str__(self):
   return f"{self.username} ({self.team.company_name} - {self.get_role_display()})"
  
