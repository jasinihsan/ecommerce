from django.urls import path
from . import views

urlpatterns = [
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:id>/', views.add_to_cart, name='add_to_cart'),  # matches view parameter
    path('cart/remove/<int:id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),  # matches view parameter
    path('checkout/', views.checkout, name='checkout'),
    path('thank-you/<int:order_id>/', views.thank_you, name='thank_you'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('place_order/', views.place_order, name='place_order'),
    path('buy-now/<int:id>/', views.buy_now, name='buy_now'),
    
    
]
