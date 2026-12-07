
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import UserProfile


def role_required(required_role):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            try:
                profile = UserProfile.objects.get(user=request.user)
            except UserProfile.DoesNotExist:
                return render(
                    request,
                    "maintenance/access_denied.html",
                    status=403,
                )

            if profile.role != required_role:
                return render(
                    request,
                    "maintenance/access_denied.html",
                    status=403,
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def tenant_required(view_func):
    return role_required("tenant")(view_func)


def manager_required(view_func):
    return role_required("manager")(view_func)


def technician_required(view_func):
    return role_required("technician")(view_func)

def admin_required(view_func):
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):

        if not request.user.is_superuser:
            return render(
                request,
                "maintenance/access_denied.html",
                status=403,
            )

        try:
            profile = UserProfile.objects.get(
                user=request.user
            )
        except UserProfile.DoesNotExist:
            return render(
                request,
                "maintenance/access_denied.html",
                status=403,
            )

        if profile.role != "admin":
            return render(
                request,
                "maintenance/access_denied.html",
                status=403,
            )

        return view_func(request, *args, **kwargs)

    return wrapper