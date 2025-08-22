from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views.auth_views import (
    ManagerRegisterView, EmployeeRegistrationView,
    UserLogin, UserLogoutView, PasswordChangeView
)
from teams.views import TeamViewSet
from .views.employee_views import EmployeeViewSet

router = DefaultRouter()
router.register(r'teams', TeamViewSet, basename='team')
router.register(r'employees', EmployeeViewSet, basename='employee')

urlpatterns = [
    path('register/manager/', ManagerRegisterView.as_view(), name='manager-register'),
    path('register/employees/', EmployeeRegistrationView.as_view(), name='employee-register'),
    path('change-password/', PasswordChangeView.as_view()),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('login/', UserLogin.as_view(), name='login'),
    path('logout/', UserLogoutView.as_view(), name='logout'),
    
     # Team & Employee endpoints
    path('', include(router.urls)),
]