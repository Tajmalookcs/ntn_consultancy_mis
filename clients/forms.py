from django import forms
from .models import Client


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = [
            'name', 'cnic', 'ntn', 'strn',
            'fbr_username', 'fbr_password',
            'business_name', 'business_type',
            'mobile', 'email', 'address',
            'filer_status', 'notes',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full Name',
            }),
            'cnic': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '12345-1234567-1',
            }),
            'ntn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 1234567-8',
            }),
            'strn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Sales Tax Registration Number',
            }),
            'fbr_username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'CNIC without dashes e.g. 3310212345678',
            }),
            'fbr_password': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'FBR IRIS password',
            }),
            'business_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Business / Trade Name',
            }),
            'business_type': forms.Select(attrs={
                'class': 'form-select',
            }),
            'mobile': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '03XX-XXXXXXX',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Full mailing address',
            }),
            'filer_status': forms.Select(attrs={
                'class': 'form-select',
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Any additional notes about this client...',
            }),
        }
