import json
from functools import wraps

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    AdminRegistrationForm,
    AssignDriverForm,
    CitizenPhoneForm,
    CitizenReportForm,
    DriverRegistrationForm,
    LoginForm,
    StatusUpdateForm,
)
from .models import CitizenReport, CollectionPoint, UserProfile

STATUS_CHOICES = CitizenReport.STATUS_CHOICES


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not hasattr(request.user, 'profile') or request.user.profile.role != role:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('home')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def get_google_maps_api_key():
    from django.conf import settings
    return getattr(settings, 'GOOGLE_MAPS_API_KEY', '')


def home(request):
    return render(request, 'garb/home.html')


def admin_register(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.role == UserProfile.ROLE_ADMIN:
            return redirect('admin_dashboard')
    if request.method == 'POST':
        form = AdminRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Admin account created successfully!')
            return redirect('admin_dashboard')
    else:
        form = AdminRegistrationForm()
    return render(request, 'garb/admin_register.html', {'form': form})


def admin_login_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.role == UserProfile.ROLE_ADMIN:
            return redirect('admin_dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user and hasattr(user, 'profile') and user.profile.role == UserProfile.ROLE_ADMIN:
                login(request, user)
                messages.success(request, 'Welcome back, Admin!')
                return redirect('admin_dashboard')
            messages.error(request, 'Invalid credentials or not an admin account.')
    else:
        form = LoginForm()
    return render(request, 'garb/admin_login.html', {'form': form})


@role_required(UserProfile.ROLE_ADMIN)
def admin_dashboard(request):
    reports = CitizenReport.objects.select_related('assigned_driver', 'assigned_driver__profile').all()
    collection_points = CollectionPoint.objects.filter(is_active=True)
    drivers = UserProfile.objects.filter(role=UserProfile.ROLE_DRIVER).select_related('user')

    stats = {
        'total_reports': reports.count(),
        'pending': reports.filter(status=CitizenReport.STATUS_PENDING).count(),
        'assigned': reports.filter(status=CitizenReport.STATUS_ASSIGNED).count(),
        'in_progress': reports.filter(status=CitizenReport.STATUS_IN_PROGRESS).count(),
        'completed': reports.filter(status=CitizenReport.STATUS_COMPLETED).count(),
        'collection_points': collection_points.count(),
        'drivers': drivers.count(),
    }

    map_data = {
        'collection_points': [
            {
                'id': p.id,
                'name': p.name,
                'address': p.address,
                'lat': p.latitude,
                'lng': p.longitude,
            }
            for p in collection_points
        ],
        'reports': [
            {
                'id': r.id,
                'phone': r.citizen_phone,
                'address': r.address,
                'description': r.description,
                'status': r.status,
                'lat': r.latitude,
                'lng': r.longitude,
                'driver': r.assigned_driver.username if r.assigned_driver else None,
                'driver_phone': (
                    r.assigned_driver.profile.phone_number
                    if r.assigned_driver and hasattr(r.assigned_driver, 'profile')
                    else None
                ),
            }
            for r in reports if r.latitude and r.longitude
        ],
    }

    return render(request, 'garb/admin_dashboard.html', {
        'reports': reports,
        'collection_points': collection_points,
        'drivers': drivers,
        'stats': stats,
        'map_data': json.dumps(map_data),
        'google_maps_api_key': get_google_maps_api_key(),
        'status_choices': STATUS_CHOICES,
    })


@role_required(UserProfile.ROLE_ADMIN)
def admin_assign_driver(request, report_id):
    report = get_object_or_404(CitizenReport, pk=report_id)
    if request.method == 'POST':
        form = AssignDriverForm(request.POST)
        if form.is_valid():
            driver_phone = form.cleaned_data['driver_phone'].strip()
            try:
                driver_profile = UserProfile.objects.select_related('user').get(
                    phone_number=driver_phone,
                    role=UserProfile.ROLE_DRIVER,
                )
                report.assigned_driver = driver_profile.user
                report.status = CitizenReport.STATUS_ASSIGNED
                report.save()
                messages.success(
                    request,
                    f'Driver {driver_profile.user.username} assigned to report #{report.id}.',
                )
            except UserProfile.DoesNotExist:
                messages.error(request, f'No driver found with phone number {driver_phone}.')
        return redirect('admin_dashboard')
    return redirect('admin_dashboard')


@role_required(UserProfile.ROLE_ADMIN)
def admin_update_status(request, report_id):
    report = get_object_or_404(CitizenReport, pk=report_id)
    if request.method == 'POST':
        form = StatusUpdateForm(request.POST)
        if form.is_valid():
            new_status = form.cleaned_data['status']
            report.status = new_status
            if new_status == CitizenReport.STATUS_COMPLETED:
                report.completed_at = timezone.now()
            else:
                report.completed_at = None
            report.save()
            messages.success(request, f'Report #{report.id} status updated to {report.get_status_display()}.')
        return redirect('admin_dashboard')
    return redirect('admin_dashboard')


def driver_register(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.role == UserProfile.ROLE_DRIVER:
            return redirect('driver_dashboard')
    if request.method == 'POST':
        form = DriverRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Driver account created successfully!')
            return redirect('driver_dashboard')
    else:
        form = DriverRegistrationForm()
    return render(request, 'garb/driver_register.html', {'form': form})


def driver_login_view(request):
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if request.user.profile.role == UserProfile.ROLE_DRIVER:
            return redirect('driver_dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user and hasattr(user, 'profile') and user.profile.role == UserProfile.ROLE_DRIVER:
                login(request, user)
                messages.success(request, 'Welcome back, Driver!')
                return redirect('driver_dashboard')
            messages.error(request, 'Invalid credentials or not a driver account.')
    else:
        form = LoginForm()
    return render(request, 'garb/driver_login.html', {'form': form})


@role_required(UserProfile.ROLE_DRIVER)
def driver_dashboard(request):
    reports = CitizenReport.objects.filter(assigned_driver=request.user)
    pending = reports.exclude(status=CitizenReport.STATUS_COMPLETED)
    completed = reports.filter(status=CitizenReport.STATUS_COMPLETED)

    map_data = {
        'pending': [
            {
                'id': r.id,
                'address': r.address,
                'description': r.description,
                'phone': r.citizen_phone,
                'status': r.status,
                'lat': r.latitude,
                'lng': r.longitude,
            }
            for r in pending if r.latitude and r.longitude
        ],
        'completed': [
            {
                'id': r.id,
                'address': r.address,
                'description': r.description,
                'phone': r.citizen_phone,
                'status': r.status,
                'lat': r.latitude,
                'lng': r.longitude,
            }
            for r in completed if r.latitude and r.longitude
        ],
    }

    return render(request, 'garb/driver_dashboard.html', {
        'reports': reports,
        'pending': pending,
        'completed': completed,
        'map_data': json.dumps(map_data),
        'google_maps_api_key': get_google_maps_api_key(),
    })


@role_required(UserProfile.ROLE_DRIVER)
@require_POST
def driver_update_status(request, report_id):
    report = get_object_or_404(CitizenReport, pk=report_id, assigned_driver=request.user)
    new_status = request.POST.get('status')
    valid_statuses = [s[0] for s in CitizenReport.STATUS_CHOICES]
    if new_status in valid_statuses:
        report.status = new_status
        if new_status == CitizenReport.STATUS_COMPLETED:
            report.completed_at = timezone.now()
        else:
            report.completed_at = None
        report.save()
        messages.success(request, f'Report #{report.id} marked as {report.get_status_display()}.')
    return redirect('driver_dashboard')


def citizen_entry(request):
    if request.method == 'POST':
        form = CitizenPhoneForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone_number'].strip()
            request.session['citizen_phone'] = phone
            return redirect('citizen_dashboard')
    else:
        form = CitizenPhoneForm()
    return render(request, 'garb/citizen_entry.html', {'form': form})


def citizen_dashboard(request):
    phone = request.session.get('citizen_phone')
    if not phone:
        return redirect('citizen_entry')

    reports = CitizenReport.objects.filter(citizen_phone=phone).select_related(
        'assigned_driver', 'assigned_driver__profile'
    )

    return render(request, 'garb/citizen_dashboard.html', {
        'phone': phone,
        'reports': reports,
    })


def citizen_report(request):
    phone = request.session.get('citizen_phone')
    if not phone:
        return redirect('citizen_entry')

    if request.method == 'POST':
        form = CitizenReportForm(request.POST)
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')
        if form.is_valid():
            report = form.save(commit=False)
            report.citizen_phone = phone
            if latitude and longitude:
                report.latitude = float(latitude)
                report.longitude = float(longitude)
            report.save()
            messages.success(request, 'Your report has been submitted successfully!')
            return redirect('citizen_dashboard')
    else:
        form = CitizenReportForm()

    return render(request, 'garb/citizen_report.html', {
        'form': form,
        'phone': phone,
        'google_maps_api_key': get_google_maps_api_key(),
    })


def citizen_logout(request):
    request.session.pop('citizen_phone', None)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@role_required(UserProfile.ROLE_DRIVER)
def driver_location_update(request):
    if request.method == 'POST':
        lat = request.POST.get('latitude')
        lng = request.POST.get('longitude')
        if lat and lng:
            request.session['driver_lat'] = float(lat)
            request.session['driver_lng'] = float(lng)
            return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)
