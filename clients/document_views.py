import os
from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from .document_forms import DocumentForm
from .models import Client, Document


@login_required
def document_list(request):
    qs = Document.objects.select_related('client').order_by('-uploaded_at')

    type_filter = request.GET.get('type', '')
    if type_filter:
        qs = qs.filter(document_type=type_filter)

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    document_type_choices = Document.DOCUMENT_TYPE_CHOICES

    context = {
        'page_obj': page_obj,
        'document_type_choices': document_type_choices,
        'type_filter': type_filter,
    }
    return render(request, 'documents/document_list.html', context)


@login_required
def document_create(request):
    initial = {}
    client_id = request.GET.get('client_id')
    client = None
    if client_id:
        client = get_object_or_404(Client, pk=client_id)
        initial['client'] = client

    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save()
            messages.success(request, f'Document "{doc.title}" uploaded successfully.')
            return redirect('client_detail', pk=doc.client.pk)
    else:
        form = DocumentForm(initial=initial)

    context = {
        'form': form,
        'client': client,
        'page_title': 'Upload Document',
    }
    return render(request, 'documents/document_form.html', context)


@login_required
def document_edit(request, pk):
    doc = get_object_or_404(Document, pk=pk)

    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=doc)
        if form.is_valid():
            # If a new file is uploaded, delete the old one from filesystem
            if 'file' in request.FILES and doc.file:
                old_path = Path(doc.file.path)
                if old_path.exists():
                    old_path.unlink()
            form.save()
            messages.success(request, f'Document "{doc.title}" updated successfully.')
            return redirect('client_detail', pk=doc.client.pk)
    else:
        form = DocumentForm(instance=doc)

    context = {
        'form': form,
        'doc': doc,
        'client': doc.client,
        'page_title': 'Edit Document',
    }
    return render(request, 'documents/document_form.html', context)


@login_required
def document_delete(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    client = doc.client

    if request.method == 'POST':
        # Delete the file from the filesystem
        if doc.file:
            file_path = Path(doc.file.path)
            if file_path.exists():
                file_path.unlink()
        doc.delete()
        messages.success(request, f'Document "{doc.title}" and its file have been permanently deleted.')
        return redirect('client_detail', pk=client.pk)

    context = {
        'doc': doc,
        'client': client,
    }
    return render(request, 'documents/document_confirm_delete.html', context)
