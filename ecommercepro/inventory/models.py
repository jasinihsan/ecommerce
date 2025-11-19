
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone


User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, default='DEFAULT_CODE')
 # ✅ added default
    description = models.TextField(blank=True, null=True)
    status = models.BooleanField(default=True)
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)  # ✅ replaced auto_now_add to avoid prompt
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, default='DEFAULT_CODE')
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='brand_images/', blank=True, null=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True)
    
    unit = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)  # ✅ same fix
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_available = models.BooleanField(default=True) 

    def __str__(self):
        return self.name

