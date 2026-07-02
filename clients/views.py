import os
import threading
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from .models import Client, Service, Payment, Document


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    error = None
    next_url = request.GET.get('next') or request.POST.get('next') or '/'
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username'), password=request.POST.get('password'))
        if user is not None:
            login(request, user)
            return redirect(next_url)
        error = 'Invalid username or password.'
    return render(request, 'login.html', {'error': error, 'next': next_url})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def shutdown_view(request):
    if request.method == 'POST':
        # Delay shutdown by 1s so response can be sent first
        threading.Timer(1.0, lambda: os._exit(0)).start()
        return render(request, 'shutdown.html')
    return render(request, 'shutdown_confirm.html')


@login_required
def dashboard(request):
    total_clients = Client.objects.count()
    active_filers = Client.objects.filter(filer_status='active_filer').count()
    pending_services = Service.objects.filter(status='pending').count()
    total_fee = Payment.objects.aggregate(t=Sum('fee_charged'))['t'] or 0
    total_paid = Payment.objects.aggregate(t=Sum('amount_paid'))['t'] or 0
    balance_due = total_fee - total_paid
    q = request.GET.get('q', '').strip()
    all_clients = Client.objects.order_by('name')
    if q:
        all_clients = all_clients.filter(
            Q(name__icontains=q) | Q(cnic__icontains=q) |
            Q(mobile__icontains=q) | Q(ntn__icontains=q) |
            Q(fbr_username__icontains=q)
        )
    recent_services = Service.objects.select_related('client').order_by('-start_date')[:10]
    return render(request, 'dashboard.html', {
        'total_clients': total_clients,
        'active_filers': active_filers,
        'pending_services': pending_services,
        'balance_due': balance_due,
        'all_clients': all_clients,
        'q': q,
        'recent_services': recent_services,
    })
