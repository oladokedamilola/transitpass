from .models import DriverProfile

def license_status(request):
    license_verified = False
    if request.user.is_authenticated and request.user.role == 'driver':
        try:
            driver_profile = DriverProfile.objects.get(user=request.user)
            license_verified = driver_profile.is_license_verified
        except DriverProfile.DoesNotExist:
            pass
    return {
        'license_verified': license_verified
    }