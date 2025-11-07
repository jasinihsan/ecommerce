from django.urls import path
from . import views

urlpatterns = [
    path('roles/', views.list_roles, name='list_roles'),
      # list all users
    path('users/', views.list_users, name='list_users'),
    path('users/new/', views.new_user, name='new_user'),
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("group_permissions/", views.group_permissions, name="group_permissions"),
    path("create_permission/", views.create_permission, name="create_permission"),
    path("edit_permission/<int:pk>/", views.edit_permission, name="edit_permission"),
    path("delete_permission/<int:pk>/", views.delete_permission, name="delete_permission"),
    path('edit_role/<int:role_id>/', views.edit_role, name='edit_role'),       # <-- add this
    path('delete_role/<int:role_id>/', views.delete_role, name='delete_role'),
    path('add_role/', views.add_role, name='add_role'),
]