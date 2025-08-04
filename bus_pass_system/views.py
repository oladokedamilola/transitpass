from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.models import User, PassengerProfile, DriverProfile, IdentityVerification, IdentityRecord
from accounts.decorators import *
from transport.models import Bus, AgberoReport, Route, TravelUpdate
import random
from django.utils import timezone

def get_profile_context(user):
    context = {
        'username': user.username,
        'email': user.email,
        'role': user.role,
        'first_name': '',
        'last_name': '',
        'full_name': user.get_full_name() if user.get_full_name() else user.username,
        'gender': '',
        'dob': '',
        'phone': None,
        'profile_image': user.profile_image if hasattr(user, 'profile_image') else None,
    }

    # Try to fetch identity and record data — skip silently if not found (for superusers)
    try:
        identity = IdentityVerification.objects.get(user=user)
        record = IdentityRecord.objects.get(id_number=identity.id_number)
        context.update({
            'first_name': record.first_name,
            'last_name': record.last_name,
            'full_name': f"{record.first_name} {record.last_name}",
            'gender': record.gender,
            'dob': record.date_of_birth,
        })
    except (IdentityVerification.DoesNotExist, IdentityRecord.DoesNotExist):
        pass

    # Role-based extra profile fields
    if user.role == 'passenger':
        profile = PassengerProfile.objects.filter(user=user).first()
        if profile:
            context['phone'] = profile.phone

    elif user.role == 'driver':
        profile = DriverProfile.objects.filter(user=user).first()
        if profile:
            context['phone'] = profile.phone
            context['license'] = profile.license_number

    return context


@login_required
@passenger_required
def passenger_dashboard(request):
    user = request.user
    context = get_profile_context(user)

    # My recent Agbero reports
    my_reports = AgberoReport.objects.filter(reporter=user).order_by('-timestamp')[:5]
    context['my_reports'] = my_reports

    # Top 5 suggested routes (can be improved with personalization later)
    context['top_routes'] = Route.objects.all()[:5]

    # Active transport passes
    from transport.models import TransportPass
    context['active_passes'] = TransportPass.objects.filter(
        user=user,
        valid_to__gte=timezone.now()
    ).order_by('-valid_to')

    # Latest travel updates from DB
    context['travel_updates'] = TravelUpdate.objects.all()[:5]

    return render(request, 'dashboards/passenger_dashboard.html', context)

@login_required
@driver_required
def driver_dashboard(request):
    context = get_profile_context(request.user)
    context['license_verified'] = bool(context.get('license'))

    # Latest travel updates from DB
    context['travel_updates'] = TravelUpdate.objects.all()[:5]

    # Only include verified Agbero reports for drivers
    context['agbero_reports'] = AgberoReport.objects.filter(verified=True).order_by('-timestamp')[:5]
    
    return render(request, 'dashboards/driver_dashboard.html', context)


@login_required
@admin_required
def admin_dashboard(request):
    context = get_profile_context(request.user)
    print("Admin Dashboard View Called")
    print("User:", request.user.username)
    print("User Role:", request.user.role)
    # System overview counts
    context['total_passengers'] = User.objects.filter(role='passenger').count()
    context['total_drivers'] = User.objects.filter(role='driver').count()
    context['total_buses'] = Bus.objects.count()
    context['total_reports'] = AgberoReport.objects.count()

    # Verification metrics
    context['verified_drivers'] = DriverProfile.objects.exclude(license_number__isnull=True).count()
    context['unverified_drivers'] = context['total_drivers'] - context['verified_drivers']

    # Agbero reports view toggle: ?view=table or ?view=cards
    view_mode = request.GET.get('view', 'cards')
    context['view_mode'] = view_mode if view_mode in ['cards', 'table'] else 'cards'
    context['agbero_reports'] = AgberoReport.objects.all().order_by('-timestamp')[:10]

    # Chart data placeholders (populate real stats in future)
    context['route_usage_data'] = Route.objects.values('name')  # or another field representing usage
    context['verification_stats'] = {
        'verified': context['verified_drivers'],
        'unverified': context['unverified_drivers']
    }

    return render(request, 'dashboards/admin_dashboard.html', context)


from django.http import JsonResponse

def agbero_map_data(request):
    reports = AgberoReport.objects.filter(verified=True).values('latitude', 'longitude')
    data = [{'lat': r['latitude'], 'lng': r['longitude']} for r in reports]

    if not data:
        # Random fallback locations within Lagos if no verified reports
        fallback_locations = [
            [6.5244, 3.3792],  # Lagos Island
            [6.5484, 3.3331],  # Oshodi
            [6.6018, 3.3515],  # Ikeja
            [6.4654, 3.4064],  # Victoria Island
            [6.4531, 3.3958],  # Lekki
        ]
        random.shuffle(fallback_locations)
        data = [{'lat': loc[0], 'lng': loc[1]} for loc in fallback_locations[:5]]

    return JsonResponse(data, safe=False)

def home_view(request):
    user = request.user if request.user.is_authenticated else None
    features = [
        {'icon': 'shield-check', 'title': 'Secure Passes', 'desc': 'Each pass is uniquely encrypted and traceable.'},
        {'icon': 'geo-alt-fill', 'title': 'Live Agbero Alerts', 'desc': 'Stay updated on dangerous zones via community reports.'},
        {'icon': 'phone', 'title': 'Mobile Friendly', 'desc': 'Access TransitPass easily on your mobile or tablet.'},
        {'icon': 'person-check', 'title': 'Verified Drivers', 'desc': 'Only approved drivers can validate your pass.'},
    ]

    verified_reports = AgberoReport.objects.filter(verified=True).order_by('-timestamp')[:10]

    return render(request, 'home.html', {
        'features': features,
        'user': user,
        'verified_reports': verified_reports
    })

@login_required
def notification_list_view(request):
    notifications = request.user.notifications.order_by('-created_at')
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'notifications.html', {'notifications': notifications})

from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

@login_required
def notification_unread_count(request):
    unread_count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'unread_count': unread_count})