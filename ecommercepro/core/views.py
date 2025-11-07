from django.shortcuts import render


def home(request):
    return render(request, 'demo_templates/index.html')

def checkout(request):
    return render(request, 'checkout.html')

def contact(request):
    return render(request, 'contact.html')


