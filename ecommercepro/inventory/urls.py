
from django.urls import path
from . import views

urlpatterns = [
    path('product_list', views.product_list, name='product_list'),
    path('add/', views.add_product, name='add_product'),
    path('edit/<int:id>/', views.edit_product, name='edit_product'),

    path('delete/<int:pk>/', views.delete_product, name='delete_product'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    
    
    path('categories/edit/<int:pk>/', views.edit_category, name='edit_category'),
    path('categories/delete/<int:id>/', views.delete_category, name='delete_category'),
    
    path('catalogue/', views.catalogue, name='catalogue'),
    
    
    path('add_brand/', views.add_brand, name='add_brand'),
    path('brands/', views.brand_list, name='brand_list'),
    path('brands/edit/<int:brand_id>/', views.edit_brand, name='edit_brand'),

    path('brands/delete/<int:id>/', views.delete_brand, name='delete_brand'),
  
    
    
]

