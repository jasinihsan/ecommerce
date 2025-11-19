from django.shortcuts import render, redirect
from inventory.models import Product, Category  
from .forms import ContactForm
from django.contrib import messages

def home(request):
    # Get all categories
    items = Category.objects.all()

    # Get featured or latest products
    data = Product.objects.filter(is_available=True).order_by('-created_at')[:8]

    context = {
        'items': items,   # for category section
        'data': data,     # for featured products section
    }

    return render(request, 'index.html', context)

def checkout(request):
    return render(request, 'checkout.html')

def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Your message has been sent successfully!")
            return redirect('contact')
    else:
        form = ContactForm()

    return render(request, 'contact.html', {"form": form})


