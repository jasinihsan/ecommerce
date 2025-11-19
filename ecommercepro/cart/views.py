from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse

from inventory.models import Product
from .models import Cart, CartItem, Order, OrderItem


@login_required
def view_cart(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()
    total = sum(item.total_price for item in cart_items)
    return render(request, 'cart/cart.html', {'cart_items': cart_items, 'total': total})


@login_required
def add_to_cart(request, id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=id)
        quantity = int(request.POST.get("quantity", 1))

        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)

        if not created:
            cart_item.quantity += quantity
        else:
            cart_item.quantity = quantity
        cart_item.save()

        messages.success(request, f"{product.name} added to cart!")
        return redirect("view_cart")
    return redirect("shop")


@login_required
def update_cart(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        qty = request.POST.get('quantity')

        if qty and qty.isdigit():
            qty = int(qty)
            if qty > 0:
                cart_item.quantity = qty
                cart_item.save()
            else:
                cart_item.delete()
        return redirect('view_cart')
    return redirect('view_cart')


@login_required
def remove_from_cart(request, item_id):
    if request.method == 'POST':
        item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        item.delete()
        return redirect('view_cart')


@login_required
def checkout(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()
    cart_total = sum(item.total_price for item in cart_items)

    countries = [
        'India', 'United States', 'Canada', 'Australia', 'United Kingdom',
        'Germany', 'France', 'Japan', 'China', 'Brazil'
    ]

    return render(request, 'cart/checkout.html', {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'countries': countries
    })


@login_required
def place_order(request):
    if request.method == "POST":
        payment_method = request.POST.get('payment_method')
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_items = cart.items.all()

        if not cart_items.exists():
            messages.error(request, "Your cart is empty.")
            return redirect('view_cart')

        total = sum(item.total_price for item in cart_items)

        # 1️⃣ Create Order
        order = Order.objects.create(
            user=request.user,
            total_amount=total,
            status='Pending',
            payment_method=payment_method,
        )

        # 2️⃣ Save OrderItems
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # 3️⃣ Clear Cart
        cart_items.delete()

        # 4️⃣ Redirect to Razorpay or COD
        if payment_method == 'razorpay':
            return redirect('payments:razorpay_demo', order_id=order.id)
        else:
            order.status = 'Placed'
            order.save()
            messages.success(request, "Order placed successfully! Payment method: Cash on Delivery.")
            return redirect('thank_you', order_id=order.id)

    return redirect('view_cart')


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


@login_required
def buy_now(request, id):
    product = get_object_or_404(Product, id=id)

    # Clear existing cart
    CartItem.objects.filter(cart__user=request.user).delete()

    # Add selected product to cart
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, _ = CartItem.objects.get_or_create(cart=cart, product=product)
    cart_item.quantity = 1
    cart_item.save()

    return redirect('checkout')
