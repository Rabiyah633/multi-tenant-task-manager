from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.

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
  
  def __str__(self):
    return self.company_name
  
  def get_user_count(self):
    return self.users.count()
  
  def get_active_users(self):
    return self.users.filter(is_active=True).count() #"users" is the reverse relation from User to Team.
  

class User(AbstractUser):
  """
    Custom User model extending Django's AbstractUser.
    Each user belongs to exactly one team and has a role.
    """
  
 # Role choices for the user
  ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('employee', 'Employee'),
    ]
  
  # Link user to a team (many users can belong to one team)
  team = models.ForeignKey(Team,related_name = 'users',on_delete=models.CASCADE)
  # adds team_id field (foreign key) in the User table.
  #Team deleted? All users in that team are deleted too.

  role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee', help_text="Role of the user in the team")

  # Track when user joined the team
  joined_team_at = models.DateTimeField(auto_now_add=True)
  
  # Override the default fields if needed
  email = models.EmailField(unique=True,help_text="User's email address (must be unique)")

  groups = models.ManyToManyField(
      'auth.Group',
      related_name='backend_users_groups',
      blank=True,
      help_text='The groups this user belongs to.',
      verbose_name='groups',
  )
  user_permissions = models.ManyToManyField(
      'auth.Permission',
      related_name='backend_users_permissions',
      blank=True,
      help_text='Specific permissions for this user.',
      verbose_name='user permissions',
  )

  # related_name="users" to define what this reverse relation will be called.

  class Meta:
    ordering = ['team__company_name','role','username']  
    verbose_name = 'User'  
    verbose_name_plural = 'Users'
  
  def __str__(self):
   return f"{self.username} ({self.team.company_name} - {self.get_role_display()})"
  
