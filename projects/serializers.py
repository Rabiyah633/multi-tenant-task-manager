from rest_framework.serializers import ModelSerializer
from projects.models import Project
from accounts.models import Role

class ProjectSerializer(ModelSerializer):
    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'created_by')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        
        if request and hasattr(request, 'user'):
            
            # If user is Manager, make team field read-only (it will be set automatically)
            if request.user.role == Role.MANAGER:
                self.fields['team'].read_only = True




