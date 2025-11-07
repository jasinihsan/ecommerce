from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import Permission
from inventory.models import Category, Product
from django.core.paginator import Paginator


def index(request):
    data = Product.objects.all()
    items = Category.objects.all()
    
    return render(request, 'index.html',{'data':data,'items':items})  # Make sure you have index.html template

def superadmin_dashboard(request):
    return render(request, 'accounts/superadmin_dashboard.html')


def group_permissions(request):
    permissions = Permission.objects.all()
    return render(request, 'grouppermissions.html', {'permissions': permissions})

def create_permission(request):
    return render(request, 'createpermission.html')

def edit_permission(request, pk):
    permission = get_object_or_404(Permission, pk=pk)
    return render(request, 'editpermission.html', {'permission': permission})

def shop(request):
    # use `status` field (True = visible)
    products_qs = Product.objects.filter(status=True)
    categories = Category.objects.filter(status=True)

    paginator = Paginator(products_qs, 9)  # 9 per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'categories': categories,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }
    return render(request, 'shop.html', context)


def category_products(request, id):
    category = get_object_or_404(Category, id=id, status=True)
    products_qs = Product.objects.filter(category=category, status=True)
    categories = Category.objects.filter(status=True)

    paginator = Paginator(products_qs, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'products': page_obj,
        'categories': categories,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
    }
    return render(request, 'shop.html', context)  # reuse same template


def product_detail(request, id):
    product = get_object_or_404(Product, id=id, status=True)
    related_products = Product.objects.filter(category=product.category, status=True).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop_single.html', context)