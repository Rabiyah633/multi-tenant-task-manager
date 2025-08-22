import django_filters as filters
from .models import Project




class ProjectFilter(filters.FilterSet):
    # filter projects by team
    team = filters.NumberFilter(field_name='team')

    #filter project by owner
    created_by = filters.NumberFilter(field_name='created_by')

    class Meta:
        model = Project
        fields = ['name']