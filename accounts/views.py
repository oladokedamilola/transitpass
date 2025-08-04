from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import *
from .models import *


def register_passenger(request):
    if request.user.is_authenticated:
        messages.error(request, 'You are already logged in!')
        return redirect('home')
    if request.method == 'POST':
        form = PassengerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'passenger'
            user.save()

            # Create passenger profile
            PassengerProfile.objects.create(
                user=user
            )

            messages.success(request, 'Passenger account created successfully!')
            return redirect('login')
        else:
            messages.success(request, 'An error occcured! please try again.')
            return redirect('register_passenger')
    else:
        form = PassengerRegistrationForm()
    return render(request, 'accounts/register_passenger.html', {'form': form})


def register_driver(request):
    if request.user.is_authenticated:
        messages.error(request, 'You are already logged in!')
        return redirect('home')
    if request.method == 'POST':
        form = DriverRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'driver'
            user.save()

            # Create driver profile
            DriverProfile.objects.create(
                user=user
            )

            messages.success(request, 'Driver account created successfully!')
            return redirect('login')
        else:
            messages.success(request, 'An error occcured! please try again.')
            return redirect('register_driver')
    else:
        form = DriverRegistrationForm()
    return render(request, 'accounts/register_driver.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        messages.error(request, 'You are already logged in!')
        return redirect('home')
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.role} {user.username}!")

                # Redirect based on role immediately
                if user.role == 'admin':
                    return redirect('admin_dashboard')
                elif user.role == 'driver':
                    return redirect('driver_dashboard')
                elif user.role == 'passenger':
                    return redirect('passenger_dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid login credentials')
    else:
        form = UserLoginForm()
    return render(request, 'accounts/login.html', {'form': form})



@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')

    
from django.utils.timezone import now

@login_required
def verify_identity(request):
    if IdentityVerification.objects.filter(user=request.user, verified=True).exists():
        return redirect('passenger_dashboard')

    if request.method == 'POST':
        form = IdentityVerificationForm(request.POST)
        if form.is_valid():
            id_type = form.cleaned_data['id_type']
            id_number = form.cleaned_data['id_number']

            try:
                record = IdentityRecord.objects.get(id_number=id_number, id_type=id_type)
            except IdentityRecord.DoesNotExist:
                messages.error(request, 'ID not found. Please try again.')
                return redirect('verify_identity')

            IdentityVerification.objects.update_or_create(
                user=request.user,
                defaults={
                    'id_type': id_type,
                    'id_number': id_number,
                    'verified': True,
                    'verified_at': now()
                }
            )

            # Auto-fill user names from the record (optional)
            request.user.first_name = record.first_name
            request.user.last_name = record.last_name
            request.user.save()

            messages.success(request, '✅ Identity verified successfully!')
            return render(request, 'accounts/verification_success.html', {'role': request.user.role})
    else:
        form = IdentityVerificationForm()

    return render(request, 'accounts/verify_identity.html', {'form': form})

@login_required
def verify_license(request):
    if request.method == 'POST':
        form = LicenseVerificationForm(request.POST)
        if form.is_valid():
            license_number = form.cleaned_data['license_number']
            user = request.user

            # License lookup
            try:
                license = LicenseRecord.objects.get(license_number=license_number)
            except LicenseRecord.DoesNotExist:
                messages.error(request, "License number not found.")
                return redirect('verify_license')

            if license.status != 'active':
                messages.error(request, "License is not active.")
                return redirect('verify_license')

            # Identity verification check
            try:
                identity_ver = IdentityVerification.objects.get(user=user, verified=True)
                identity = IdentityRecord.objects.get(id_number=identity_ver.id_number)
            except (IdentityVerification.DoesNotExist, IdentityRecord.DoesNotExist):
                messages.error(request, "You must verify your identity before verifying your license.")
                return redirect('verify_license')

            # Compare fields
            fields_to_match = ['first_name', 'last_name', 'middle_name', 'gender', 'date_of_birth']
            mismatched_fields = [
                field for field in fields_to_match
                if getattr(identity, field) != getattr(license, field)
            ]
            if mismatched_fields:
                messages.error(request, "License details do not match your verified identity.")
                return redirect('verify_license')

            # Save or update DriverProfile
            driver_profile, created = DriverProfile.objects.update_or_create(
                user=user,
                defaults={
                    'license_number': license.license_number,
                    'phone': license.phone_number,
                    'address': license.address
                }
            )
            print("Saved address:", driver_profile.address)  # Debug print

            messages.success(request, "License successfully verified.")
            return redirect('driver_dashboard')
    else:
        form = LicenseVerificationForm()

    return render(request, 'accounts/verify_license.html', {'form': form})

from .utils import *

@login_required
def update_profile(request):
    user = request.user
    profile_form = None

    if user.role == 'passenger':
        profile, _ = PassengerProfile.objects.get_or_create(user=user)
        profile_form_class = PassengerProfileForm
    elif user.role == 'driver':
        profile, _ = DriverProfile.objects.get_or_create(user=user)
        profile_form_class = DriverProfileForm
    else:
        profile = None
        profile_form_class = None

    if request.method == 'POST':
        # Handle filename sanitization before binding to form
        files = request.FILES.copy()
        if 'profile_image' in files:
            files['profile_image'] = shorten_uploaded_filename(files['profile_image'])

        user_form = UserUpdateForm(request.POST, files, instance=user)
        profile_form = profile_form_class(request.POST, instance=profile) if profile else None

        if user_form.is_valid() and (not profile_form or profile_form.is_valid()):
            user_form.save()
            if profile_form:
                profile_form.save()

            if user.role == 'admin':
                return redirect('admin_dashboard')
            elif user.role == 'driver':
                return redirect('driver_dashboard')
            elif user.role == 'passenger':
                return redirect('passenger_dashboard')
            else:
                return redirect('home')
    else:
        user_form = UserUpdateForm(instance=user)
        profile_form = profile_form_class(instance=profile) if profile else None

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'user': user,
    }
    return render(request, 'accounts/profile_update.html', context)