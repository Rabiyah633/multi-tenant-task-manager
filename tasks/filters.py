import django_filters as filters
from .models import Task


class TaskFilter(filters.FilterSet):

 # filter tasks by status
  status = filters.CharFilter(field_name= 'status',lookup_expr  ='iexact')
 # filter task by user
  user = filters.NumberFilter(field_name='assigned_to')
  
 # filter tasks by date range

  date_range = filters.DateFromToRangeFilter(field_name='deadline')

  project = filters.NumberFilter(field_name='project')

  class Meta:
    model = Task
    fields = []