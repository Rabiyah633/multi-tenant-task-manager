from django.db import models
from django.conf import settings

class Team(models.Model):
  company_name= models.CharField(max_length = 25 , unique=False)
  description = models.TextField(max_length=100,blank =True,null = True)
  created_at = models.DateTimeField(auto_now_add=True) 
  updated_at = models.DateTimeField(auto_now=True) 
  is_active = models.BooleanField(default = True)
  created_by = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE,
        related_name='team_created_by'
    )


  
  
  
  class Meta:
   ordering = ['company_name']
  
