from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),# example route
    path('superadmin-dashboard/', views.superadmin_dashboard, name='superadmin_dashboard'),
    path('group_permissions/', views.group_permissions, name='group_permissions'),
    path('create_permission/', views.create_permission, name='create_permission'),
    path('edit_permission/<int:pk>/', views.edit_permission, name='edit_permission'),
    
    path('shop/', views.shop, name='shop'),
    path('shop/category/<int:id>/', views.category_products, name='category_products'),
    path('shop/product/<int:id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('category/<int:category_id>/', views.shop_by_category, name='shop_by_category'),


]
