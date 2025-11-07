# accounts/urls.py


from django.urls import path
from . import views

urlpatterns = [
    path('home', views.home, name='home'),
    path('checkout/', views.checkout, name='checkout'),
    path('contact/', views.contact, name='contact'),
]
