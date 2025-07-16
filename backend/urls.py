from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import TeamViewSet, UserViewSet ,CustomTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView, CustomTokenObtainPairView, LogoutView


router = DefaultRouter()# Register the viewsets with the router
router.register(r'teams', TeamViewSet, basename='team')
router.register(r'users', UserViewSet, basename='user')


urlpatterns = [
    path('', include(router.urls)), # Include the router's URLs
    path('token/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'), # Login
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'), # Token refresh
    path('logout/', LogoutView.as_view()), # Logout endpoint
]
# This will automatically generate the following endpoints:
# - /api/teams/ (GET, POST)
# - /api/teams/{id}/ (GET, PUT, DELETE)
# - /api/users/ (GET, POST)
# - /api/users/{id}/ (GET, PUT, DELETE)