from django.utils import timezone
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from accounts.models import User
from geopy.geocoders import Nominatim

from .forms import *
from .models import AgberoReport, TransportPass, Route, Bus, Notification

from accounts.decorators import passenger_required, driver_required, license_required, admin_required
from accounts.models import PassengerProfile
# ===============================
# PASSENGER VIEWS
# ===============================
@login_required
@passenger_required
def purchase_pass(request):
    user = request.user
    try:
        passenger_profile = PassengerProfile.objects.get(user=user)
    except PassengerProfile.DoesNotExist:
        messages.error(request, "Passenger profile not found.")
        return redirect('dashboard')

    if request.method == 'POST':
        form = TransportPassForm(request.POST, passenger_profile=passenger_profile)
        if form.is_valid():
            form.save(user=user)
            messages.success(request, "Pass purchased successfully!")
            return redirect('my_passes')
    else:
        form = TransportPassForm(passenger_profile=passenger_profile)

    return render(request, 'transport/passengers/purchase_pass.html', {'form': form})


@passenger_required
@login_required
def my_passes(request):
    """
    Show a list of all passes purchased by the passenger, most recent first.
    Each pass displays details including QR code and expiry.
    """
    passes = TransportPass.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'transport/passengers/my_passes.html', {'passes': passes})



@login_required
@passenger_required
def report_agbero(request):
    """
    Allow a passenger to report 'agbero' incidents (tout harassment).
    Requires location (lat/lng) and description. Marked unverified by default.
    """
    if request.method == 'POST':
        form = AgberoReportForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            location = data['location']
            reason = data['reason']
            description = dict(REPORT_REASONS).get(reason, 'Other')
            if reason == 'other':
                description = data['other_description']

            # Geocode location
            geolocator = Nominatim(user_agent="agbero_report_app")
            geo = geolocator.geocode(location)
            if not geo:
                form.add_error('location', "Couldn't locate this place. Please check spelling.")
            else:
                report = AgberoReport.objects.create(
                    reporter=request.user,
                    description=description,
                    location=location,
                    latitude=geo.latitude,
                    longitude=geo.longitude
                )

                # ✅ Notify all admins about the new report
                admins = User.objects.filter(role='admin')
                for admin in admins:
                    Notification.objects.create(
                        recipient=admin,
                        message=f"A new agbero report was submitted at {location}.",
                        type='report',
                        report=report
                    )

                messages.success(request, "Agbero report submitted successfully.")
                return redirect('passenger_dashboard')
    else:
        form = AgberoReportForm()

    return render(request, 'transport/passengers/report_agbero.html', {'form': form})

@passenger_required
@login_required
def routes_list(request):
    """
    View all available transport routes.
    Each route contains name, description, and comma-separated stops.
    """
    routes = Route.objects.all()
    for route in routes:
        route.stop_list = [s.strip() for s in route.stops.split(',')]
    return render(request, 'transport/passengers/routes.html', {'routes': routes})


@passenger_required
@login_required
def agbero_map_view(request):
    """
    Show a map view of all verified agbero reports using markers.
    The frontend fetches map data via the JSON endpoint below.
    """
    return render(request, 'transport/passengers/agbero_map.html')



def agbero_report_map_data(request):
    """
    Provide JSON data of all verified agbero reports.
    Used by map view to place markers (lat/lng and popup info).
    """
    reports = AgberoReport.objects.filter(verified=True)
    data = [
        {
            'lat': report.latitude,
            'lng': report.longitude,
            'location': report.location_name or "Unknown Location",
            'description': report.description[:100] + "..." if len(report.description) > 100 else report.description,
            'timestamp': report.created_at.strftime('%b %d, %Y %I:%M %p')
        }
        for report in reports
    ]
    return JsonResponse(data, safe=False)


# ===============================
# DRIVER VIEWS
# ===============================
@license_required
@driver_required
@login_required
def validate_pass(request):
    """
    Driver validates a transport pass either by scanning the QR code
    or manually entering the unique pass ID.
    Valid pass must be paid, and within valid_from and valid_to.
    """
    result = None
    is_valid = False
    transport_pass = None

    if request.method == 'POST':
        pass_id = request.POST.get('pass_id', '').strip().upper()

        try:
            transport_pass = TransportPass.objects.get(pass_id=pass_id)
            now = timezone.now()

            if transport_pass.is_paid and transport_pass.valid_from <= now <= transport_pass.valid_to:
                result = "✅ Valid Pass"
                is_valid = True
            elif not transport_pass.is_paid:
                result = "❌ This pass has not been paid for."
            else:
                result = "❌ This pass has expired or is not yet active."
        except TransportPass.DoesNotExist:
            result = "❌ Invalid Pass ID"

    return render(request, 'transport/driver/validate_pass.html', {
        'result': result,
        'pass_obj': transport_pass,
        'is_valid': is_valid,
         'now': timezone.now()
    })

@login_required
@license_required
@driver_required
def driver_report_agbero(request):
    """
    Allow a driver to report 'agbero' incidents (tout harassment).
    Requires location (lat/lng) and description. Marked unverified by default.
    """
    if request.method == 'POST':
        form = AgberoReportForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            location = data['location']
            reason = data['reason']
            description = dict(REPORT_REASONS).get(reason, 'Other')
            if reason == 'other':
                description = data['other_description']

            # Geocode location
            geolocator = Nominatim(user_agent="agbero_report_app")
            geo = geolocator.geocode(location)
            if not geo:
                form.add_error('location', "Couldn't locate this place. Please check spelling.")
            else:
                report = AgberoReport.objects.create(
                    reporter=request.user,
                    description=description,
                    location=location,
                    latitude=geo.latitude,
                    longitude=geo.longitude
                )

                # ✅ Notify all admins about the new driver report
                admins = User.objects.filter(role='admin')
                for admin in admins:
                    Notification.objects.create(
                        recipient=admin,
                        message=f"A new agbero report was submitted by a driver at {location}.",
                        type='report',
                        report=report
                    )

                messages.success(request, "Agbero report submitted successfully.")
                return redirect('driver_dashboard')
    else:
        form = AgberoReportForm()

    return render(request, 'transport/driver/report_agbero.html', {'form': form})



@license_required
@login_required
@driver_required
def assigned_route_view(request):
    """
    Show driver's assigned route, including stops.
    Route is linked to the bus assigned to the driver.
    """
    bus = Bus.objects.filter(driver=request.user).first()

    context = {
        'bus': bus,
    }

    return render(request, 'transport/driver/assigned_route.html', context)

@license_required
@driver_required
@login_required
def agbero_map_view_driver(request):
    """
    Driver's view of verified agbero reports on a map.
    Same data source as passenger, but in driver UI section.
    """
    return render(request, 'transport/driver/agbero_map.html')


def agbero_report_map_data(request):
    reports = AgberoReport.objects.filter(verified=True)
    data = [
        {
            "lat": report.latitude,
            "lng": report.longitude,
            "description": report.description,
            "location": report.location,
            "timestamp": report.timestamp.strftime("%Y-%m-%d %H:%M")
        }
        for report in reports
    ]
    return JsonResponse(data, safe=False)



# ===============================
# ADMIN VIEWS
# ===============================
@login_required
@admin_required
def all_passes_view(request):
    """
    View all issued transport passes in the system.
    """
    passes = TransportPass.objects.select_related('user').order_by('-created_at')
    return render(request, 'transport/admin/all_passes.html', {'passes': passes})


@login_required
@admin_required
def routes_manage_view(request):
    routes = Route.objects.all()

    # Handle updates
    if request.method == 'POST':
        if 'edit_route_id' in request.POST:
            route_id = request.POST['edit_route_id']
            name = request.POST['name']
            stops = request.POST['stops']
            try:
                route = Route.objects.get(id=route_id)
                route.name = name
                route.stops = stops
                route.save()
                messages.success(request, "Route updated.")
            except Route.DoesNotExist:
                messages.error(request, "Route not found.")
        else:
            name = request.POST['name']
            stops = request.POST['stops']
            Route.objects.create(name=name, stops=stops)
            messages.success(request, "Route created.")

        return redirect('routes_manage')

    return render(request, 'transport/admin/routes_manage.html', {'routes': routes})


@login_required
@admin_required
def delete_route(request, route_id):
    """
    Delete a specific route by ID.
    """
    route = get_object_or_404(Route, id=route_id)
    route.delete()
    messages.success(request, "Route deleted.")
    return redirect('routes_manage')

from accounts.models import DriverProfile, User as UserModel

@login_required
@admin_required
def buses_manage_view(request):
    """
    View and assign buses to verified drivers and routes.
    Sends notification to the assigned driver.
    """
    buses = Bus.objects.select_related('route', 'driver')

    # ✅ Filter only verified drivers
    verified_driver_ids = DriverProfile.objects.filter(license_number__isnull=False).values_list('user_id', flat=True)
    drivers = UserModel.objects.filter(role='driver', id__in=verified_driver_ids)

    routes = Route.objects.all()

    if request.method == 'POST':
        plate = request.POST.get('plate_number')
        route_id = request.POST.get('route')
        driver_id = request.POST.get('driver')
        capacity = request.POST.get('capacity') or 14

        if plate and route_id and driver_id:
            bus = Bus.objects.create(
                plate_number=plate,
                capacity=capacity,
                route_id=route_id,
                driver_id=driver_id
            )

            # ✅ Send notification to driver
            Notification.objects.create(
                recipient_id=driver_id,
                message=f"You have been assigned to drive bus {plate} on route '{bus.route.name}'."
            )

            messages.success(request, "Bus registered and driver notified.")
            return redirect('buses_manage')

    return render(request, 'transport/admin/buses_manage.html', {
        'buses': buses,
        'drivers': drivers,
        'routes': routes
    })


@login_required
@admin_required
def edit_bus(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)

    if request.method == 'POST':
        bus.plate_number = request.POST['plate_number']
        bus.route = Route.objects.get(id=request.POST['route'])
        bus.driver = User.objects.get(id=request.POST['driver'])
        bus.save()
        messages.success(request, "Bus updated.")
        return redirect('buses_manage')

    routes = Route.objects.all()
    drivers = User.objects.filter(role='driver')
    return render(request, 'admin/edit_bus.html', {'bus': bus, 'routes': routes, 'drivers': drivers})

@login_required
@admin_required
def delete_bus(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    bus.delete()
    messages.success(request, "Bus deleted.")
    return redirect('buses_manage')


@login_required
@admin_required
def agbero_reports_admin(request):
    """
    View all agbero reports. Admin can verify/unverify each.
    """
    reports = AgberoReport.objects.select_related('reporter').order_by('-timestamp')

    if request.method == 'POST':
        report_id = request.POST.get('report_id')
        action = request.POST.get('action')

        report = get_object_or_404(AgberoReport, id=report_id)
        if action == 'verify':
            report.verified = True
            report.save()

            # Send notification to all passengers and drivers
            users = User.objects.filter(role__in=['passenger', 'driver'])

            for user in users:
                Notification.objects.create(
                    recipient=user,
                    message=f"⚠️ Agbero activity reported at {report.location} on {report.timestamp.strftime('%Y-%m-%d %H:%M')}. Stay alert!",
                    type='agbero_alert'
                )

            messages.success(request, "Report verified and users notified.")
        elif action == 'unverify':
            report.verified = False
            report.save()
            messages.success(request, "Report unverified.")

        return redirect('agbero_reports_admin')

    return render(request, 'transport/admin/agbero_reports.html', {'reports': reports})

from django.contrib.auth import get_user_model
from accounts.models import IdentityVerification


User = get_user_model()

@login_required
@admin_required
def driver_verifications_view(request):
    User = get_user_model()

    # Only fetch users with an associated DriverProfile
    drivers = User.objects.filter(driverprofile__isnull=False).select_related('driverprofile')

    verified_drivers = []

    for driver in drivers:
        try:
            identity = IdentityVerification.objects.get(user=driver)
            identity_verified = identity.verified
        except IdentityVerification.DoesNotExist:
            identity_verified = False

        license_verified = driver.driverprofile.is_license_verified

        # Attach both statuses to the user object dynamically
        driver.identity_verified = identity_verified
        driver.license_verified = license_verified

        verified_drivers.append(driver)

    return render(request, 'transport/admin/driver_verifications.html', {'drivers': verified_drivers})

@login_required
@admin_required
def assign_driver(request):
    if request.method == 'POST':
        bus_id = request.POST.get('bus_id')
        driver_id = request.POST.get('driver_id')
        bus = get_object_or_404(Bus, pk=bus_id)
        driver = get_object_or_404(User, pk=driver_id)

        # Check license verification before assignment
        try:
            driver_profile = DriverProfile.objects.get(user=driver)
            if not driver_profile.is_license_verified:
                messages.error(request, f"{driver.get_full_name()} is not license-verified.")
                return redirect('buses_manage')
        except DriverProfile.DoesNotExist:
            messages.error(request, "Driver profile not found.")
            return redirect('buses_manage')

        # Assign driver to bus
        bus.driver = driver
        bus.save()

        # Send notification
        Notification.objects.create(
            recipient=driver,
            message=f"You have been assigned to a new bus (Plate No: {bus.plate_number}) on route '{bus.route.name}'.",
            type='route_assignment'
        )

        messages.success(request, f"{driver.get_full_name()} has been assigned to bus {bus.plate_number}.")
        
    return redirect('buses_manage')

@login_required
@admin_required
def update_route(request, route_id):
    if request.method == 'POST':
        route = get_object_or_404(Route, id=route_id)
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        stops = request.POST.get('stops')

        if name and stops:
            route.name = name
            route.description = description
            route.stops = stops
            route.save()
            messages.success(request, 'Route updated successfully.')
        else:
            messages.error(request, 'Please fill in the required fields.')

    return redirect('routes_manage')


@login_required
@admin_required
def report_detail_map(request, report_id):
    """
    Display a single Agbero report on a map for admin review.
    """
    report = get_object_or_404(AgberoReport, id=report_id)
    return render(request, 'transport/admin/report_detail_map.html', {'report': report})



@login_required
@admin_required
def create_travel_update(request):
    if request.method == 'POST':
        form = TravelUpdateForm(request.POST, request.FILES)
        if form.is_valid():
            update = form.save(commit=False)
            update.created_by = request.user
            update.save()
            return redirect('travel_update_list')
    else:
        form = TravelUpdateForm()

    return render(request, 'transport/admin/create_travel_update.html', {'form': form})


@login_required
@admin_required
def edit_travel_update(request, pk):
    update = get_object_or_404(TravelUpdate, pk=pk)

    if request.method == 'POST':
        form = TravelUpdateForm(request.POST, request.FILES, instance=update)
        if form.is_valid():
            form.save()
            return redirect('travel_update_detail', pk=update.pk)
    else:
        form = TravelUpdateForm(instance=update)

    return render(request, 'transport/edit_travel_update.html', {'form': form, 'update': update})

@login_required
@admin_required
def delete_travel_update(request, pk):
    update = get_object_or_404(TravelUpdate, pk=pk)

    if request.method == 'POST':
        update.delete()
        return redirect('travel_update_list')

    return render(request, 'transport/delete_travel_update.html', {'update': update})

from django.core.paginator import Paginator

def travel_update_list(request):
    updates = TravelUpdate.objects.all()
    paginator = Paginator(updates, 7)  # 7 updates per page

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'transport/travel_update_list.html', {'page_obj': page_obj})

def travel_update_detail(request, pk):
    update = get_object_or_404(TravelUpdate, pk=pk)
    return render(request, 'transport/travel_update_detail.html', {'update': update})