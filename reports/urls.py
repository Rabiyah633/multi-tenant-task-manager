
from django.urls import path
from . import views

urlpatterns = [
    path('task-status-count/', views.TaskStatusCountView.as_view(), name='task-status-count'),
    path('user-task-completion/', views.UserTaskCompletionView.as_view(), name='user-task-completion'),
    path('recently-updated-tasks/', views.RecentlyUpdatedTasksView.as_view(), name='recently-updated-tasks'),
]