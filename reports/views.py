from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from tasks.models import Task
from core.permissions import IsManager
from accounts.models import Role


# 1. Count of tasks per status (with project details)
class TaskStatusCountView(APIView):
    permission_classes = [IsManager]
    
    def get(self, request):
        # Get tasks based on user role
        if request.user.role == Role.ADMIN:
            # Admin can see all tasks
            tasks = Task.objects.select_related('project').all()
        else:
            # Manager can only see tasks from their team's projects
            tasks = Task.objects.select_related('project').filter(project__team=request.user.team)
        
        # Count tasks by status (overall summary)
        status_counts = tasks.values('status').annotate(count=Count('id'))
        
        # Get detailed tasks with project info
        detailed_tasks = []
        for task in tasks:
            detailed_tasks.append({
                'id': task.id,
                'title': task.title,
                'status': task.status,
                'project_name': task.project.name,
                'project_id': task.project.id,
                'assigned_to': task.assigned_to.username if task.assigned_to else None,
            })
        
        # Format the summary
        summary = {}
        for item in status_counts:
            summary[item['status']] = item['count']
        
        return Response({
            'summary': summary,
            'tasks': detailed_tasks,
            'total_tasks': len(detailed_tasks)
        })
    

# 2. Task completion per user over date range (with project details)
class UserTaskCompletionView(APIView):
    permission_classes = [IsManager]
    
    def get(self, request):
        # Get date range (default: last 30 days)
        days = int(request.query_params.get('days', 30))
        start_date = timezone.now() - timedelta(days=days)
        
        # Get tasks based on user role
        if request.user.role == Role.ADMIN:
            # Admin can see all completed tasks
            completed_tasks = Task.objects.select_related('project', 'assigned_to').filter(
                status='done',
                updated_at__gte=start_date
            )
        else:
            # Manager can only see completed tasks from their team's projects
            completed_tasks = Task.objects.select_related('project', 'assigned_to').filter(
                status='done',
                updated_at__gte=start_date,
                project__team=request.user.team
            )
        
        # Get completed tasks per user with task details
        users_with_completed_tasks = completed_tasks.values(
            'assigned_to__username', 'assigned_to__first_name', 'assigned_to__last_name'
        ).annotate(
            completed_tasks=Count('id')
        )
        
        # Get detailed task list
        detailed_tasks = []
        for task in completed_tasks:
            detailed_tasks.append({
                'id': task.id,
                'title': task.title,
                'status': task.status,
                'project_name': task.project.name,
                'project_id': task.project.id,
                'assigned_to': task.assigned_to.username if task.assigned_to else None,
                'completed_at': task.updated_at
            })
        
        # Format the user summary
        user_summary = []
        for user_data in users_with_completed_tasks:
            user_summary.append({
                'username': user_data['assigned_to__username'],
                'name': f"{user_data['assigned_to__first_name'] or ''} {user_data['assigned_to__last_name'] or ''}".strip(),
                'completed_tasks': user_data['completed_tasks']
            })
        
        return Response({
            'date_range_days': days,
            'user_summary': user_summary,
            'completed_tasks': detailed_tasks,
            'total_completed': len(detailed_tasks)
        })
    
# 3. Recently updated tasks (last 7 days)
class RecentlyUpdatedTasksView(APIView):
    permission_classes = [IsManager]
    
    def get(self, request):
        # Get limit (default: 10 tasks)
        limit = int(request.query_params.get('limit', 10))
        last_week = timezone.now() - timedelta(days=7)
        
        # Get tasks based on user role
        if request.user.role == Role.ADMIN:
            # Admin can see all recently updated tasks
            recent_tasks = Task.objects.select_related('project', 'assigned_to').filter(
                updated_at__gte=last_week
            ).order_by('-updated_at')[:limit]
        else:
            # Manager can only see recently updated tasks from their team's projects
            recent_tasks = Task.objects.select_related('project', 'assigned_to').filter(
                updated_at__gte=last_week,
                project__team=request.user.team
            ).order_by('-updated_at')[:limit]
        
        # Format the response
        result = []
        for task in recent_tasks:
            result.append({
                'id': task.id,
                'title': task.title,
                'status': task.status,
                'project_name': task.project.name,
                'assigned_to': task.assigned_to.username if task.assigned_to else None,
                'updated_at': task.updated_at
            })
        
        return Response({
            'count': len(result),
            'tasks': result
        })