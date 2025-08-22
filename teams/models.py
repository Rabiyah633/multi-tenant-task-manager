from django.db import models
from django.conf import settings

class Team(models.Model):
  company_name= models.CharField(max_length = 25 , unique=False)
  description = models.TextField(max_length=100,blank =True,null = True)
  created_at = models.DateTimeField(auto_now_add=True) # set on creation only
  updated_at = models.DateTimeField(auto_now=True) # updates every save
  is_active = models.BooleanField(default = True)
  created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,   # always safest way
        on_delete=models.CASCADE,
        related_name='team_created_by'
    )


  
  
  
  class Meta:
   ordering = ['company_name']  # Ordering by company name alphabetically as field is char field
  
