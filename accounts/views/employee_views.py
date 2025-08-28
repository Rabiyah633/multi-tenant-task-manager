from rest_framework.decorators import action
from rest_framework import status, viewsets
from rest_framework.response import Response
from accounts.models import User
from tasks.models import Task 
from accounts.serializers import EmployeeReadSerializer
from core.permissions import IsManager


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(role="employee")  
    serializer_class = EmployeeReadSerializer
    permission_classes = [IsManager]

    def get_queryset(self):
        # Only return employees in the same team as the logged-in manager
        return User.objects.filter(role="employee", team=self.request.user.team)
    
    @action(detail=True, methods=['patch'], url_path="deactivate")
    def deactivate_employee(self, request, pk=None):
        employee = self.get_object()

        # Only deactivate employees in manager's team
        if employee.team != request.user.team:
            return Response(
                {"error": "You can only deactivate employees in your team."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Deactivate account
        employee.is_active = False
        employee.save()

        # Unassign tasks
        tasks_updated = Task.objects.filter(
            assigned_to=employee, 
            status__in=["todo", "in_progress"]  # optional: only unassign active tasks
        ).update(assigned_to=None)

        return Response(
            {
                "message": f"Employee {employee.username} has been deactivated.",
                "tasks_unassigned": tasks_updated
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['patch'], url_path="activate")
    def activate_employee(self, request, pk=None):
        employee = self.get_object()

        if employee.team != request.user.team:
            return Response(
                {"error": "You can only activate employees in your team."},
                status=status.HTTP_403_FORBIDDEN
            )

        employee.is_active = True
        employee.save()

        return Response(
            {"message": f"Employee {employee.username} has been re-activated."},
            status=status.HTTP_200_OK
        )
