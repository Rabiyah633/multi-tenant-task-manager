# projects/policies.py
from typing import Optional
from django.db.models import QuerySet
from accounts.models import Role, User
from projects.models import Project
from tasks.models import Task

# ---- role helpers -----------------------------------------------------------
def is_system_admin(user: User) -> bool:
    # Django-level superuser (system scope)
    return bool(getattr(user, "is_superuser", False))

def is_app_admin(user: User) -> bool:
    # Business-level admin in your Role enum
    return getattr(user, "role", None) == Role.ADMIN

def is_manager(user: User) -> bool:
    return getattr(user, "role", None) == Role.MANAGER

def is_employee(user: User) -> bool:
    return getattr(user, "role", None) == Role.EMPLOYEE

def same_team(user: User, team) -> bool:
    if not team:
        return False
    return getattr(user, "team_id", None) == getattr(team, "id", None)


# ---- project policies -------------------------------------------------------
def can_view_project(user: User, project: Project) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, project.team):
        return True
    # Employees have no project visibility in this spec
    return False

def can_modify_project(user: User, project: Project) -> bool:
    # Update/delete
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, project.team):
        return True
    return False

def can_create_project_in_team(user: User, team) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, team):
        return True
    return False


# ---- task policies ----------------------------------------------------------
def task_base_queryset_for(user: User) -> QuerySet:
    if is_system_admin(user) or is_app_admin(user):
        return Task.objects.all()
    if is_manager(user):
        # tasks under projects of manager's team
        return Task.objects.filter(project__team=user.team)
    if is_employee(user):
        return Task.objects.filter(assigned_to=user)
    return Task.objects.none()

def can_view_task(user: User, task: Task) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, task.project.team):
        return True
    if is_employee(user) and task.assigned_to_id == user.id:
        return True
    return False

def can_create_task_under_project(user: User, project: Project) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, project.team):
        return True
    return False

def can_delete_task(user: User, task: Task) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, task.project.team):
        return True
    return False

def can_update_task(user: User, task: Task) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, task.project.team):
        return True
    return False


def can_assign_task(user: User, task: Task, assignee: Optional[User]) -> bool:

    if is_system_admin(user) or is_app_admin(user):
        return True
    
    # 2. Only managers can assign tasks (employees cannot)
    if not is_manager(user):
        return False
    
    # 3. Manager-specific checks
    manager_team = user.team
    
    # Check if manager has a team assigned
    if not manager_team:
        return False
    
    # Check if the task belongs to a project under manager's team
    if not same_team(user, task.project.team):
        return False
    
    # If unassigning (assignee is None), allow it
    if assignee is None:
        return True
    
    # Check if assignee is an employee from the same team
    if not (is_employee(assignee) and same_team(assignee, manager_team)):
        return False
    
    return True



def can_update_task_status(user: User, task: Task) -> bool:
    if is_system_admin(user) or is_app_admin(user):
        return True
    if is_manager(user) and same_team(user, task.project.team):
        return True
    if is_employee(user) and task.assigned_to_id == user.id:
        return True
    return False
