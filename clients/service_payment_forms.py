from django import forms
from .models import Client, Service, Payment


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            'client', 'service_type', 'status',
            'start_date', 'completion_date', 'tax_year', 'notes',
        ]
        widgets = {
            'client': forms.Select(attrs={
                'class': 'form-select',
            }),
            'service_type': forms.Select(attrs={
                'class': 'form-select',
            }),
            'status': forms.Select(attrs={
                'class': 'form-select',
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'completion_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'tax_year': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2024 or 2024-25',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes about this service...',
            }),
        }


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = [
            'client', 'service', 'fee_charged', 'amount_paid',
            'payment_date', 'payment_method', 'notes',
        ]
        widgets = {
            'client': forms.Select(attrs={
                'class': 'form-select',
            }),
            'service': forms.Select(attrs={
                'class': 'form-select',
            }),
            'fee_charged': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0',
            }),
            'amount_paid': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0',
            }),
            'payment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-select',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes about this payment...',
            }),
        }
