from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from .models import Client, Service, Payment
from .service_payment_forms import ServiceForm, PaymentForm


# ─── Service Views ─────────────────────────────────────────────────────────────

@login_required
def service_list(request):
    qs = Service.objects.select_related('client').all()

    status_filter = request.GET.get('status', '')
    type_filter = request.GET.get('type', '')

    if status_filter:
        qs = qs.filter(status=status_filter)
    if type_filter:
        qs = qs.filter(service_type=type_filter)

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'status_choices': Service.STATUS_CHOICES,
        'service_type_choices': Service.SERVICE_TYPE_CHOICES,
        'status_filter': status_filter,
        'type_filter': type_filter,
    }
    return render(request, 'services/service_list.html', context)


@login_required
def service_create(request):
    client_id = request.GET.get('client_id') or request.POST.get('client_id')
    initial = {}
    if client_id:
        initial['client'] = client_id

    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save()
            messages.success(request, 'Service added successfully.')
            return redirect('client_detail', pk=service.client.pk)
    else:
        form = ServiceForm(initial=initial)

    return render(request, 'services/service_form.html', {
        'form': form,
        'title': 'Add Service',
        'client_id': client_id,
    })


@login_required
def service_edit(request, pk):
    service = get_object_or_404(Service, pk=pk)

    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service updated successfully.')
            return redirect('client_detail', pk=service.client.pk)
    else:
        form = ServiceForm(instance=service)

    return render(request, 'services/service_form.html', {
        'form': form,
        'title': 'Edit Service',
        'service': service,
        'client_id': service.client.pk,
    })


@login_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk)

    if request.method == 'POST':
        client_pk = service.client.pk
        service.delete()
        messages.success(request, 'Service deleted successfully.')
        return redirect('client_detail', pk=client_pk)

    return render(request, 'services/service_confirm_delete.html', {
        'service': service,
    })


# ─── Payment Views ─────────────────────────────────────────────────────────────

@login_required
def payment_list(request):
    qs = Payment.objects.select_related('client', 'service').all()

    method_filter = request.GET.get('method', '')
    if method_filter:
        qs = qs.filter(payment_method=method_filter)

    # Aggregates over the filtered queryset
    totals = qs.aggregate(
        total_fee=Sum('fee_charged'),
        total_paid=Sum('amount_paid'),
    )
    total_fee = totals['total_fee'] or 0
    total_paid = totals['total_paid'] or 0
    total_balance = total_fee - total_paid

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'payment_method_choices': Payment.PAYMENT_METHOD_CHOICES,
        'method_filter': method_filter,
        'total_fee': total_fee,
        'total_paid': total_paid,
        'total_balance': total_balance,
    }
    return render(request, 'payments/payment_list.html', context)


@login_required
def payment_create(request):
    client_id = request.GET.get('client_id') or request.POST.get('client_id')
    initial = {}
    if client_id:
        initial['client'] = client_id

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save()
            messages.success(request, 'Payment recorded successfully.')
            return redirect('client_detail', pk=payment.client.pk)
    else:
        form = PaymentForm(initial=initial)

    return render(request, 'payments/payment_form.html', {
        'form': form,
        'title': 'Add Payment',
        'client_id': client_id,
    })


@login_required
def payment_edit(request, pk):
    payment = get_object_or_404(Payment, pk=pk)

    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Payment updated successfully.')
            return redirect('client_detail', pk=payment.client.pk)
    else:
        form = PaymentForm(instance=payment)

    return render(request, 'payments/payment_form.html', {
        'form': form,
        'title': 'Edit Payment',
        'payment': payment,
        'client_id': payment.client.pk,
    })


@login_required
def payment_delete(request, pk):
    payment = get_object_or_404(Payment, pk=pk)

    if request.method == 'POST':
        client_pk = payment.client.pk
        payment.delete()
        messages.success(request, 'Payment deleted successfully.')
        return redirect('client_detail', pk=client_pk)

    return render(request, 'payments/payment_confirm_delete.html', {
        'payment': payment,
    })
