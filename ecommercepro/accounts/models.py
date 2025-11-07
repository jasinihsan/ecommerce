from django.db import models
from django.contrib.auth.models import BaseUserManager, AbstractBaseUser
from django.utils import timezone
import random
import string

# ---------------- Custom User Manager ----------------
class CustomUserManager(BaseUserManager):
    def create_user(self, first_name=None, last_name=None, email=None, password=None, otp=None, user_type='user'):
        if not email:
            raise ValueError('User must have an email address')

        user = self.model(
            email=self.normalize_email(email),
            first_name=first_name,
            last_name=last_name,
            user_key=self.generate_unique_alphanumeric_key(),
            otp=otp,
            user_type=user_type,
        )
        user.set_password(password)
        user.is_active = True  # optional: activate by default
        user.save(using=self._db)
        return user

    def create_superuser(self, first_name, last_name, email, password=None):
        user = self.create_user(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
            user_type='superadmin'
        )
        user.is_admin = True
        user.is_staff = True
        user.is_superadmin = True
        user.is_verified = True
        user.save(using=self._db)
        return user

    def generate_unique_alphanumeric_key(self):
        """Generate a unique alphanumeric key"""
        while True:
            key = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
            if not self.model.objects.filter(user_key=key).exists():
                return key

# ---------------- Custom User Model ----------------
class CustomUser(AbstractBaseUser):
    USER_TYPE_CHOICES = (
        ('superadmin', 'Super Admin'),
        ('admin', 'Admin'),
        ('sales_manager', 'Sales Manager'),
        ('customer_care', 'Customer Care'),
        ('employee', 'Employee'),
        ('user', 'User'),
    )

    first_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(max_length=100, unique=True)
    profile_image = models.ImageField(upload_to='profile_images/', default='default/default_profile.jpg', blank=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    user_key = models.CharField(max_length=10, unique=True, editable=False, null=True, blank=True)
    otp = models.CharField(max_length=6, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='user')

    date_joined = models.DateTimeField(default=timezone.now)
    last_login = models.DateTimeField(default=timezone.now)
    is_admin = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    is_superadmin = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    objects = CustomUserManager()

    def __str__(self):
        return self.email

    def has_perm(self, perm, obj=None):
        return self.is_admin

    def has_module_perms(self, app_label):
        return True
