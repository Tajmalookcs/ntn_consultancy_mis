import threading
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse

from .models import Client, Service, Payment, Document
from .forms import ClientForm


def _open_iris(username, password):
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.common.keys import Keys
    from webdriver_manager.chrome import ChromeDriverManager
    import time

    options = webdriver.ChromeOptions()
    options.add_argument('--start-maximized')
    options.add_experimental_option('detach', True)

    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()),
        options=options
    )

    driver.get('https://iris.fbr.gov.pk/login')

    wait = WebDriverWait(driver, 20)

    # Wait for page to fully load
    time.sleep(3)

    # IRIS 2.0 uses Angular — fields are input elements, fill by placeholder
    try:
        # Find username field by placeholder text "CNIC/NTN"
        u_field = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//input[@placeholder='CNIC/NTN' or @placeholder='CNIC/NTN ' or contains(@placeholder,'CNIC')]")
        ))
        u_field.click()
        u_field.clear()
        # Use JS to set value (works better with Angular)
        driver.execute_script("arguments[0].value = arguments[1];", u_field, username)
        u_field.send_keys(Keys.SPACE)
        u_field.send_keys(Keys.BACK_SPACE)
        time.sleep(0.5)
    except Exception as e:
        print(f'Username field error: {e}')

    try:
        # Find password field by placeholder
        p_field = driver.find_element(
            By.XPATH, "//input[@placeholder='Password' or @type='password']"
        )
        p_field.click()
        p_field.clear()
        driver.execute_script("arguments[0].value = arguments[1];", p_field, password)
        p_field.send_keys(Keys.SPACE)
        p_field.send_keys(Keys.BACK_SPACE)
        time.sleep(0.5)
    except Exception as e:
        print(f'Password field error: {e}')


@csrf_exempt
def client_add_api(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    if request.META.get('REMOTE_ADDR', '') not in ('127.0.0.1', '::1'):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    import json
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    cnic = data.get('cnic', '').strip()
    if not cnic:
        return JsonResponse({'error': 'CNIC is required'}, status=400)
    if Client.objects.filter(cnic=cnic).exists():
        return JsonResponse({'error': f'Client with CNIC {cnic} already exists'}, status=400)

    client = Client.objects.create(
        name=data.get('name', '').strip(),
        cnic=cnic,
        fbr_username=data.get('fbr_username', '').strip(),
        fbr_password=data.get('fbr_password', '').strip(),
        mobile=data.get('mobile', '').strip(),
    )
    response = JsonResponse({'success': True, 'id': client.pk, 'name': client.name or client.cnic})
    response['Access-Control-Allow-Origin'] = '*'
    return response


def client_creds_api(request, pk):
    # Only allow from localhost (extension calls this directly)
    if request.META.get('HTTP_ORIGIN', '') not in ('', 'chrome-extension://') and \
       not request.META.get('REMOTE_ADDR', '') in ('127.0.0.1', '::1'):
        return JsonResponse({'error': 'Forbidden'}, status=403)
    client = get_object_or_404(Client, pk=pk)
    response = JsonResponse({
        'fbr_username': client.fbr_username,
        'fbr_password': client.fbr_password,
    })
    response['Access-Control-Allow-Origin'] = '*'
    return response


@login_required
def iris_login(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if not client.fbr_username or not client.fbr_password:
        return JsonResponse({'status': 'error', 'message': 'No FBR credentials saved for this client.'})
    threading.Thread(
        target=_open_iris,
        args=(client.fbr_username, client.fbr_password),
        daemon=True
    ).start()
    return JsonResponse({'status': 'ok', 'message': f'Opening IRIS for {client.name or client.cnic}...'})


@login_required
def client_export_excel(request):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from django.http import HttpResponse

    q = request.GET.get('q', '').strip()
    qs = Client.objects.order_by('name')
    if q:
        qs = qs.filter(
            Q(name__icontains=q) | Q(cnic__icontains=q) |
            Q(ntn__icontains=q) | Q(mobile__icontains=q) | Q(business_name__icontains=q)
        )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Clients'

    headers = ['#', 'Full Name', 'CNIC', 'NTN', 'STRN', 'Business Name', 'Business Type',
               'Mobile', 'Email', 'Filer Status', 'FBR Username', 'FBR Password', 'Address', 'Date Added']

    header_fill = PatternFill('solid', start_color='1A3A5C')
    header_font = Font(bold=True, color='FFFFFF')

    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    for row_num, c in enumerate(qs, 2):
        ws.append([
            row_num - 1, c.name, c.cnic, c.ntn, c.strn, c.business_name,
            c.get_business_type_display(), c.mobile, c.email,
            c.get_filer_status_display(), c.fbr_username, c.fbr_password,
            c.address, str(c.date_added),
        ])

    col_widths = [5, 25, 18, 15, 15, 30, 20, 15, 25, 15, 18, 20, 30, 14]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="clients.xlsx"'
    wb.save(response)
    return response


@login_required
def client_search_api(request):
    q = request.GET.get('q', '').strip()
    if len(q) < 1:
        return JsonResponse({'results': [], 'exact_url': None})

    qs = Client.objects.filter(
        Q(name__icontains=q) |
        Q(cnic__icontains=q) |
        Q(ntn__icontains=q) |
        Q(mobile__icontains=q) |
        Q(business_name__icontains=q) |
        Q(fbr_username__icontains=q)
    ).order_by('name')[:20]

    results = []
    for c in qs:
        results.append({
            'id': c.pk,
            'name': c.name or '(No Name)',
            'cnic': c.cnic,
            'ntn': c.ntn or '',
            'mobile': c.mobile or '',
            'business_name': c.business_name or '',
            'url': f'/clients/{c.pk}/',
        })

    # Exact match: only one result OR query matches CNIC/NTN exactly
    exact_url = None
    if len(results) == 1:
        exact_url = results[0]['url']
    else:
        for c in qs:
            if q.lower() == (c.name or '').lower() or q == c.cnic or q == c.ntn:
                exact_url = f'/clients/{c.pk}/'
                break

    response = JsonResponse({'results': results, 'exact_url': exact_url})
    response['Access-Control-Allow-Origin'] = '*'
    return response


@login_required
def client_list(request):
    q = request.GET.get('q', '').strip()
    clients = Client.objects.order_by('name')

    if q:
        clients = clients.filter(
            Q(name__icontains=q) |
            Q(cnic__icontains=q) |
            Q(ntn__icontains=q) |
            Q(mobile__icontains=q)
        )

    total_count = Client.objects.count()
    filtered_count = clients.count()

    paginator = Paginator(clients, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'clients/client_list.html', {
        'page_obj': page_obj,
        'q': q,
        'total_count': total_count,
        'filtered_count': filtered_count,
    })


@login_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    services = client.services.all()
    payments = client.payments.all()
    documents = client.documents.all()

    total_services = services.count()
    total_fee = sum(p.fee_charged for p in payments)
    total_paid = sum(p.amount_paid for p in payments)
    balance_due = total_fee - total_paid

    return render(request, 'clients/client_detail.html', {
        'client': client,
        'services': services,
        'payments': payments,
        'documents': documents,
        'total_services': total_services,
        'total_fee': total_fee,
        'total_paid': total_paid,
        'balance_due': balance_due,
    })


@login_required
def client_create(request):
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            messages.success(request, f'Client "{client.name}" has been added successfully.')
            return redirect('client_detail', pk=client.pk)
    else:
        form = ClientForm()

    return render(request, 'clients/client_form.html', {
        'form': form,
        'page_title': 'Add Client',
        'is_edit': False,
    })


@login_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'Client "{client.name}" has been updated successfully.')
            return redirect('client_detail', pk=client.pk)
    else:
        form = ClientForm(instance=client)

    return render(request, 'clients/client_form.html', {
        'form': form,
        'client': client,
        'page_title': 'Edit Client',
        'is_edit': True,
    })


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        name = client.name
        client.delete()
        messages.success(request, f'Client "{name}" has been deleted.')
        return redirect('client_list')

    return render(request, 'clients/client_confirm_delete.html', {
        'client': client,
    })
