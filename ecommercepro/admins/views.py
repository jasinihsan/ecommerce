from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Permission, Group
from django.contrib import messages
from django.contrib.contenttypes.models import ContentType
from django.http import HttpResponseForbidden
from accounts.models import CustomUser
from accounts.views import role_required  # Reuse your role decorator
from .models import Role  # Assuming Role model is defined in admins/models.py

# ---------------- Admin Dashboard ----------------
@login_required
@role_required(["admin"])
def admin_dashboard(request):
    return render(request, "accounts/admin.html")


# ---------------- Group Permissions ----------------
@login_required
@role_required(["superadmin", "admin"])
def group_permissions(request):
    groups = Group.objects.all().prefetch_related("permissions")
    return render(request, "admin/grouppermissions.html", {"groups": groups})


# ---------------- Create Permission ----------------

@login_required
@role_required(["superadmin", "admin"])
def create_permission(request):
    roles = Role.objects.all()  # <-- All roles from DB
    permissions = Permission.objects.all()

    if request.method == "POST":
        role_id = request.POST.get("role")  # Dropdown selected role
        role = Role.objects.get(id=role_id)
        permission_ids = request.POST.getlist("permissions")
        role.permissions.set(Permission.objects.filter(id__in=permission_ids))
        role.save()
        return redirect("list_roles")

    return render(request, "admin/createpermission.html", {"roles": roles, "permissions": permissions})
# ---------------- Edit Permission ----------------
@login_required
@role_required(["superadmin", "admin"])
def edit_permission(request, pk):
    permission = get_object_or_404(Permission, id=pk)
   
    if request.method == "POST":
        name = request.POST.get("name")
        codename = request.POST.get("codename")

        if not name or not codename:
            messages.error(request, "All fields are required")
        elif Permission.objects.exclude(id=permission.id).filter(codename=codename).exists():
            messages.error(request, "Another permission with this codename already exists")
        else:
            permission.name = name
            permission.codename = codename
            permission.save()
            messages.success(request, "Permission updated successfully")
            return redirect("group_permissions")

    return render(request, "editpermission.html", {"permission": permission})


# ---------------- Delete Permission ----------------
@login_required
@role_required(["superadmin", "admin"])
def delete_permission(request, pk):
    permission = get_object_or_404(Permission, id=pk)

    if request.method == "POST":
        permission.delete()
        messages.success(request, "Permission deleted successfully")
        return redirect("group_permissions")

    return render(request, "confirm_delete_permission.html", {"permission": permission})


def list_roles(request):
    roles = Role.objects.all()
    return render(request, 'admin/list_roles.html', {'roles': roles})



def edit_role(request, role_id):
    role = get_object_or_404(Role, id=role_id)
    if request.method == "POST":
        role.name = request.POST.get("role_name")
        role.description = request.POST.get("role_description")
        permission_ids = request.POST.getlist("permissions")
        role.permissions.set(Permission.objects.filter(id__in=permission_ids))
        role.save()
        return redirect("list_roles")
    permissions = Permission.objects.all()
    return render(request, "admin/edit_roles.html", {"role": role, "permissions": permissions})

def delete_role(request, role_id):
    role = get_object_or_404(Role, id=role_id)
    role.delete()
    return redirect("list_roles")

def add_role(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')

        if Role.objects.filter(name=name).exists():
            messages.error(request, "Role with this name already exists!")
        else:
            Role.objects.create(name=name, description=description)
            messages.success(request, "Role created successfully!")
            return redirect('list_roles')

    return render(request, 'admin/add_roles.html')

@login_required
@role_required(["admin", "superadmin"])
def new_user(request):
    roles = Role.objects.all()  # fetch roles from DB

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")
        role_id = request.POST.get("role")
        mobile = request.POST.get("mobile", "").strip()

        # Validate full_name
        if not full_name:
            messages.error(request, "Full name is required!")
            return render(request, "admin/newuser.html", {"roles": roles})

        # Split full_name safely
        parts = full_name.split()
        first_name = parts[0]
        last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

        # Password check
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, "admin/newuser.html", {"roles": roles})

        # Email uniqueness
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "User with this email already exists!")
            return render(request, "admin/newuser.html", {"roles": roles})

        # Get role object
        role = get_object_or_404(Role, id=role_id)

        # Create user
        user = CustomUser.objects.create_user(
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password,
            user_type=role.name
        )

        # Optional: save mobile if CustomUser has this field
        if hasattr(user, 'mobile'):
            user.mobile = mobile
            user.save()

        messages.success(request, "New user created successfully!")
        return redirect("list_users")

    return render(request, "admin/newuser.html", {"roles": roles})


@login_required
@role_required(["admin", "superadmin"])
def list_users(request):
    users = CustomUser.objects.all()
    return render(request, "admin/userlists.html", {"users": users})