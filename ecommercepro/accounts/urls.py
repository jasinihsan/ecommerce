# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path('send-otp/', views.send_otp, name='send_otp'),
    

    path("superadmin/dashboard/", views.superadmin_dashboard, name="superadmin_dashboard"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    
    
   
    path('user-dashboard/', views.user_dashboard, name='user_dashboard'),
]
