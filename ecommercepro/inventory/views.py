
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product , Category , Brand 
from .forms import ProductForm , CategoryForm , BrandForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required   


def product_list(request):
    products = Product.objects.select_related('category', 'brand', 'created_by').all()
    return render(request, 'inventory/product_list.html', {'products': products})
 
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)  # ✅ Include files for image upload
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user  # ✅ Track who added it
            product.save()
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'inventory/add_product.html', {'form': form})

def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    brands = Brand.objects.all()

    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.category_id = request.POST.get('category')
        product.brand_id = request.POST.get('brand')
        product.sku = request.POST.get('sku')
        product.unit = request.POST.get('unit')
        product.quantity = request.POST.get('quantity')
        product.price = request.POST.get('price')
        product.status = request.POST.get('status')
        product.description = request.POST.get('description')

        if 'image' in request.FILES:
            product.image = request.FILES['image']

        product.save()
        return redirect('product_list')

    context = {
        'product': product,
        'categories': categories,
        'brands': brands,
    }
    return render(request, 'inventory/edit_product.html', context)
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        return redirect('product_list')
    return render(request, 'inventory/delete_product.html', {'product': product})

def add_category(request):
    from .forms import CategoryForm  # Import here to avoid circular imports
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'inventory/add_category.html', {'form': form})

def category_list(request):
    from .models import Category  # Import here to avoid circular imports
    categories = Category.objects.all()
    return render(request, 'inventory/category_list.html', {'categories': categories})


def add_category(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        description = request.POST.get('description')
        status = request.POST.get('status') == 'True'
        image = request.FILES.get('image')

        Category.objects.create(
            name=name,
            code=code,
            description=description,
            status=status,
            image=image,
            created_by=request.user if request.user.is_authenticated else None
        )
        return redirect('category_list')

    return render(request, 'inventory/add_category.html')

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'inventory/category_list.html', {'categories': categories})


def edit_category(request, pk):
    category = get_object_or_404(Category, id=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            if form.has_changed():  # Detect changes
                form.save()
                messages.success(request, "Category updated successfully!")
            else:
                messages.info(request, "No changes detected.")
            return redirect('category_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CategoryForm(instance=category)

    return render(request, 'inventory/edit_category.html', {'form': form})

def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        category.delete()
        return redirect('category_list')
    return render(request, 'inventory/delete_category.html', {'category': category})

def add_brand(request):
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('brand_list')
    else:
        form = BrandForm()
    return render(request, 'inventory/add_brand.html', {'form': form})

def brand_list(request):
    brands = Brand.objects.all().order_by('-id')
    return render(request, 'inventory/brand_list.html', {'brands': brands})

def edit_brand(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == 'POST':
        form = BrandForm(request.POST, request.FILES, instance=brand)
        if form.is_valid():
            form.save()
            return redirect('brand_list')
    else:
        form = BrandForm(instance=brand)
    return render(request, 'inventory/add_brand.html', {'form': form, 'edit': True})

def delete_brand(request, brand_id):
    brand = get_object_or_404(Brand, id=brand_id)
    if request.method == 'POST':
        brand.delete()
        return redirect('brand_list')
    return render(request, 'confirm_delete_brand.html', {'brand': brand})


def catalogue(request):
    category = request.GET.get('category')
    products = Product.objects.all()
    if category:
        products = products.filter(category=category)

    categories = Product.objects.values_list('category', flat=True).distinct()
    return render(request, 'inventory/catalogue.html', {'products': products, 'categories': categories}) 
        