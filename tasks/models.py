from django.db import models
from accounts.models import User
from projects.models import Project

class Task(models.Model):

    class Status(models.TextChoices):
        TODO = 'todo', 'To Do'
        IN_PROGRESS = 'in_progress', 'In Progress'
        DONE = 'done', 'Done'

    title = models.CharField(max_length=100, help_text="Title of the task")
    description = models.TextField(blank=True, null=True, help_text="Description of the task")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)

    project = models.ForeignKey(
        Project,
        related_name="tasks",   
        on_delete=models.CASCADE
    )
    created_by = models.ForeignKey(
        User,
        related_name="tasks_created_by", 
        on_delete=models.PROTECT,      
        null=False,                    
        blank=False

    )
    assigned_to = models.ForeignKey(
        User,
        related_name="tasks_assigned_to",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    deadline = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)