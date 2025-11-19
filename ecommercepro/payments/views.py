from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
import razorpay
from cart.models import Order
from cart.models import OrderItem
from decimal import Decimal
from django.http import JsonResponse

def razorpay_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    print("==== Razorpay Debug ====")
    print("KEY_ID:", settings.RAZORPAY_KEY_ID)
    print("KEY_SECRET:", settings.RAZORPAY_KEY_SECRET)
    print("=========================")

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    payment = client.order.create({
        "amount": int(order.total_amount * 100),
        "currency": "INR",
        "payment_capture": 1,
    })

    context = {
        "order": order,
        "payment": payment,
        "razorpay_key": settings.RAZORPAY_KEY_ID,
    }
    return render(request, "payments/razorpay_payment.html", context)

@csrf_exempt
def payment_success(request):
    if request.method == "POST":
        razorpay_payment_id = request.POST.get('razorpay_payment_id')
        razorpay_order_id = request.POST.get('razorpay_order_id')
        razorpay_signature = request.POST.get('razorpay_signature')

        order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)
        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            order.status = 'Paid'
            order.razorpay_payment_id = razorpay_payment_id
            order.save()
            return redirect('thank_you', order_id=order.id)
        except razorpay.errors.SignatureVerificationError:
            order.status = 'Payment Failed'
            order.save()
            return render(request, 'payments/payment_failed.html', {'order': order})

    return redirect('home')



@login_required
def razorpay_demo(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # --- Calculate total from OrderItem rows (safe) ---
    order_items = OrderItem.objects.filter(order=order)
    total_amount = Decimal('0.00')
    for item in order_items:
        price = getattr(item, 'price', 0) or 0
        qty = getattr(item, 'quantity', 0) or 0
        total_amount += Decimal(price) * Decimal(qty)

    # --- Try to update order model only if it has a concrete field to store total ---
    possible_fields = ['total_amount', 'total_price', 'total', 'amount']  # common names
    field_to_update = None
    for f in possible_fields:
        if f in [field.name for field in order._meta.get_fields()]:
            # ensure it's a concrete field (not m2m, pk, property)
            model_field = order._meta.get_field(f)
            if not (model_field.many_to_many or model_field.primary_key):
                field_to_update = f
                break

    if field_to_update:
        # set and save only that field
        setattr(order, field_to_update, total_amount)
        order.save(update_fields=[field_to_update])
    else:
        # do not attempt to save a non-existing field (avoids ValueError)
        # optional: store in a transient attribute for template only
        order._calculated_total = total_amount

    # Debug prints (remove in production)
    print("DEBUG: calculated_total =", total_amount)
    print("DEBUG: order field updated:", field_to_update)

    # Pass amount to template (prefer this in template)
    context = {
        'order': order,
        'amount': total_amount,
    }
    return render(request, 'payments/razorpay_demo.html', context)

@csrf_exempt
def payment_verify(request):
    if request.method == "POST":
        data = request.POST

        razorpay_order_id = data.get('razorpay_order_id')
        razorpay_payment_id = data.get('razorpay_payment_id')
        razorpay_signature = data.get('razorpay_signature')

        order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)

        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })

            order.status = "Paid"
            order.save()

            return JsonResponse({'status': 'success'})

        except:
            return JsonResponse({'status': 'failed'})

    return JsonResponse({'status': 'invalid'})