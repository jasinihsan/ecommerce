from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from inventory.models import Product
from .models import Cart, Order, OrderItem

@login_required
def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)
    
    qty = request.POST.get('quantity', 1)
    try:
        qty = int(qty)
        if qty < 1:
            qty = 1
    except ValueError:
        qty = 1

    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += qty
    else:
        cart_item.quantity = qty
    cart_item.save()
    
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'cart/cart.html', {'cart_items': cart_items, 'total': total})

@login_required
def remove_from_cart(request, id):
    item = get_object_or_404(Cart, id=id, user=request.user)
    item.delete()
    return redirect('view_cart')

@login_required
def update_cart(request, id):
    item = get_object_or_404(Cart, id=id, user=request.user)
    if request.method == 'POST':
        qty = request.POST.get('quantity')
        if qty.isdigit():
            item.quantity = int(qty)
            item.save()
    return redirect('view_cart')

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)
    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('shop')

    total = sum(item.total_price() for item in cart_items)

    if request.method == 'POST':
        # Create order
        order = Order.objects.create(user=request.user, total_amount=total)

        # Create order items
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # Clear cart
        cart_items.delete()

        # Redirect to thank you page with order ID
        return redirect('thank_you', order_id=order.id)

    return render(request, 'cart/checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
def thank_you(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'cart/thankyou.html', {'order': order})

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    return render(request, 'shop_single.html', {
        'product': product,
        'related_products': related_products
    })
