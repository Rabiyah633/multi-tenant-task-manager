from rest_framework.serializers import ModelSerializer
from projects.models import Project
from accounts.models import Role

class ProjectSerializer(ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'created_by','team')





