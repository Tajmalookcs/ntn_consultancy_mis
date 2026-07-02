from django import forms
from .models import Client, Document


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['client', 'document_type', 'title', 'file', 'notes']
        widgets = {
            'client': forms.Select(attrs={
                'class': 'form-select',
            }),
            'document_type': forms.Select(attrs={
                'class': 'form-select',
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. CNIC — Front & Back, Tax Return 2024',
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
            'notes': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Optional remarks about this document',
            }),
        }
