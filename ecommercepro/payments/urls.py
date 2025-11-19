
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('razorpay_payment/<int:order_id>/', views.razorpay_payment, name='razorpay_payment'),
    path('payment_success/', views.payment_success, name='payment_success'),
    path('payments :razorpay_demo/<int:order_id>/', views.razorpay_demo, name='razorpay_demo'),
    path('payment-verify/', views.payment_verify, name='payment_verify')

]