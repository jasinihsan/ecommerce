from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden, JsonResponse
from django.core.mail import send_mail
from django.conf import settings
import random, time
from .models import CustomUser
from .forms import CustomUserChangeForm
from cart.models import Order

# ---------------- ROLE-BASED DECORATOR ----------------
def role_required(allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect("login")
            if request.user.user_type not in allowed_roles:
                return HttpResponseForbidden("You are not allowed here.")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# ---------------- DASHBOARDS ----------------
@login_required
@role_required(["superadmin"])
def superadmin_dashboard(request):
    return render(request, "accounts/superadmin_dashboard.html")


@login_required
@role_required(["admin"])
def admin_dashboard(request):
    return render(request, "accounts/admin_dashboard.html")


@login_required
@role_required(["employee"])
def employee_dashboard(request):
    return render(request, "accounts/employee_dashboard.html")


@login_required
@role_required(["user"])
def user_dashboard(request):
    return render(request, "accounts/user_dashboard.html")


# ---------------- SEND OTP (AJAX) ----------------
def send_otp(request):
    if request.method == "POST":
        email = request.POST.get("email")

        if not email:
            return JsonResponse({'status': 'failed', 'message': 'Email is required.'})

        if CustomUser.objects.filter(email=email).exists():
            return JsonResponse({'status': 'failed', 'message': 'This email is already registered.'})

        otp = str(random.randint(100000, 999999))
        request.session['otp_data'] = {'otp': otp, 'email': email, 'time': time.time()}

        subject = "Your OTP for Registration"
        message = f"Your OTP is {otp}. Do not share it with anyone."
        send_mail(subject, message, settings.EMAIL_HOST_USER, [email])

        return JsonResponse({'status': 'success', 'message': 'OTP sent successfully!'})
    
    return JsonResponse({'status': 'failed', 'message': 'Invalid request.'})


# ---------------- REGISTER WITH OTP ----------------
def register(request):
    if request.method == 'POST' and 'register_user' in request.POST:
        email = request.POST.get('email')
        otp_entered = request.POST.get('otp')
        password = request.POST.get('password')
        confirm_password = request.POST.get('password2')

        otp_data = request.session.get('otp_data')

        if not otp_data or otp_data['email'] != email:
            messages.error(request, "Please resend OTP.")
            return redirect('register')

        # OTP expiry (5 min)
        if time.time() - otp_data['time'] > 300:
            messages.error(request, "OTP expired. Please resend.")
            del request.session['otp_data']
            return redirect('register')

        if otp_entered != otp_data['otp']:
            messages.error(request, "Invalid OTP. Please try again.")
            return redirect('register')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        # ✅ Create user (no username)
        user = CustomUser.objects.create_user(
            first_name='',
            last_name='',
            email=email,
            password=password,
            otp=otp_data['otp'],
            user_type='user'
        )
        user.is_active = True
        user.save()

        del request.session['otp_data']
        messages.success(request, "Registration successful! Please log in.")
        return redirect('login')

    return render(request, 'accounts/register.html')



# ---------------- LOGIN ----------------
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.email}!")

            if user.user_type == 'superadmin':
                return redirect('superadmin_dashboard')
            elif user.user_type == 'admin':
                return redirect('admin_dashboard')
            elif user.user_type == 'employee':
                return redirect('employee_dashboard')
            else:
                return redirect('user_dashboard')
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('login')

    return render(request, 'accounts/login.html')


# ---------------- LOGOUT ----------------
@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


@login_required
def profile(request):
    # replace with real context/template
    return render(request, 'accounts/profile.html', {})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('user_dashboard')
    else:
        form = CustomUserChangeForm(instance=request.user)

    return render(request, 'accounts/edit_profile.html', {'form': form})

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/my_orders.html', {'orders': orders})



@login_required
def wishlist(request):
    # If you have a Wishlist model, replace the placeholder
    # items = Wishlist.objects.filter(user=request.user)
    items = []  # placeholder
    return render(request, 'accounts/wishlist.html', {'items': items})