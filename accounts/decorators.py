from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user_role = getattr(request.user, 'role', None)
            if request.user.is_authenticated and user_role == role:
                return view_func(request, *args, **kwargs)
            messages.error(request, "Unauthorized access.")
            return redirect('home')
        return wrapper
    return decorator


# Shortcut decorators
passenger_required = role_required('passenger')
driver_required = role_required('driver')
admin_required = role_required('admin')

from django.shortcuts import redirect
from accounts.models import DriverProfile

def license_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        try:
            profile = DriverProfile.objects.get(user=request.user)
            if not profile.is_license_verified:
                return redirect('verify_license')
        except DriverProfile.DoesNotExist:
            return redirect('verify_license')
        return view_func(request, *args, **kwargs)
    return _wrapped_view