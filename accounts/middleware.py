from django.shortcuts import redirect
from .models import IdentityVerification

class IdentityVerificationMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip check if user is not logged in or not accessing dashboard
        if not request.user.is_authenticated or not request.path.startswith('/dashboard/'):
            return self.get_response(request)

        # Skip check for admin users
        if request.user.role == 'admin' or request.user.is_superuser:
            return self.get_response(request)

        # Enforce identity verification
        is_verified = IdentityVerification.objects.filter(user=request.user, verified=True).exists()
        if not is_verified and not request.path.startswith('/verify-identity'):
            return redirect('verify_identity')

        return self.get_response(request)

