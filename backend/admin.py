from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Team


# Register your models here.

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
  class TeamAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'is_active', 'created_at', 'updated_at', 'get_user_count', 'get_active_users')
    list_filter = ('is_active',)
    search_fields = ('company_name', 'description')
    ordering = ('company_name',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (                                                 #Groups fields in admin panel by logical sections
        (None, {'fields': ('company_name', 'description')}),
        ('Status Info', {'fields': ('is_active',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )

    def get_user_count(self, obj):
        return obj.get_user_count()
    get_user_count.short_description = "Total Users"

    def get_active_users(self, obj):
        return obj.get_active_users()
    get_active_users.short_description = "Active Users"

@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    model = User
    list_display = ('username', 'email', 'team', 'role', 'is_active', 'last_login', 'date_joined')
    list_filter = ('team', 'role', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'team__company_name')
    ordering = ('team__company_name', 'username')

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Team & Role Info', {'fields': ('team', 'role', 'joined_team_at')}),
        ('Permissions', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            )
        }),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'password1', 'password2',
                'first_name', 'last_name', 'team', 'role',
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            ),
        }),
    )

    readonly_fields = ('joined_team_at', 'last_login', 'date_joined')