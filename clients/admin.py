from django.contrib import admin
from django.utils.html import format_html, mark_safe
from .models import Client, Service, Payment, Document


class ServiceInline(admin.TabularInline):
    model = Service
    extra = 0
    fields = ('service_type', 'status', 'start_date', 'completion_date', 'tax_year')
    show_change_link = True


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ('service', 'fee_charged', 'amount_paid', 'payment_date', 'payment_method')
    show_change_link = True


class DocumentInline(admin.TabularInline):
    model = Document
    extra = 0
    fields = ('document_type', 'title', 'file', 'notes')
    show_change_link = True


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'cnic', 'ntn', 'strn', 'business_name',
        'business_type', 'mobile', 'filer_status', 'balance_due_display', 'date_added'
    )
    list_filter = ('business_type', 'filer_status', 'date_added')
    search_fields = ('name', 'cnic', 'ntn', 'strn', 'business_name', 'mobile', 'email')
    readonly_fields = ('date_added', 'last_updated', 'balance_due_display')
    inlines = [ServiceInline, PaymentInline, DocumentInline]

    fieldsets = (
        ('Personal Information', {
            'fields': ('name', 'cnic', 'mobile', 'email', 'address')
        }),
        ('Tax Identifiers', {
            'fields': ('ntn', 'strn', 'filer_status')
        }),
        ('Business Details', {
            'fields': ('business_name', 'business_type')
        }),
        ('Notes & Status', {
            'fields': ('notes', 'balance_due_display', 'date_added', 'last_updated')
        }),
    )

    def balance_due_display(self, obj):
        balance = obj.balance_due
        if balance > 0:
            return format_html('<span style="color:red; font-weight:bold;">Rs. {}</span>', f'{balance:,.0f}')
        return mark_safe('<span style="color:green;">Rs. 0</span>')
    balance_due_display.short_description = 'Balance Due'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('client', 'service_type', 'status', 'start_date', 'completion_date', 'tax_year')
    list_filter = ('service_type', 'status', 'start_date')
    search_fields = ('client__name', 'client__cnic', 'client__ntn', 'notes')
    autocomplete_fields = ['client']

    fieldsets = (
        (None, {
            'fields': ('client', 'service_type', 'status', 'tax_year')
        }),
        ('Dates', {
            'fields': ('start_date', 'completion_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'client', 'service', 'fee_charged', 'amount_paid',
        'balance_display', 'payment_date', 'payment_method'
    )
    list_filter = ('payment_method', 'payment_date')
    search_fields = ('client__name', 'client__cnic', 'client__ntn')
    autocomplete_fields = ['client']

    def balance_display(self, obj):
        bal = obj.balance
        if bal > 0:
            return format_html('<span style="color:red;">Rs. {}</span>', f'{bal:,.0f}')
        return mark_safe('<span style="color:green;">Rs. 0</span>')
    balance_display.short_description = 'Balance'


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('client', 'document_type', 'title', 'uploaded_at')
    list_filter = ('document_type', 'uploaded_at')
    search_fields = ('client__name', 'client__cnic', 'title')
    autocomplete_fields = ['client']


admin.site.site_header = 'NTN Consultancy MIS'
admin.site.site_title = 'NTN Consultancy'
admin.site.index_title = 'Client & Tax Management'
