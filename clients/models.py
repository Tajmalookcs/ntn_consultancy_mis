from django.db import models


class Client(models.Model):
    BUSINESS_TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('sole_proprietor', 'Sole Proprietor'),
        ('aop', 'AOP (Association of Persons)'),
        ('pvt_ltd', 'Private Limited Company'),
        ('public_ltd', 'Public Limited Company'),
        ('ngo', 'NGO / Trust'),
    ]

    FILER_STATUS_CHOICES = [
        ('active_filer', 'Active Filer'),
        ('non_filer', 'Non-Filer'),
        ('inactive', 'Inactive'),
    ]

    # Identity
    name = models.CharField(max_length=200, blank=True, verbose_name='Full Name')
    cnic = models.CharField(max_length=15, unique=True, verbose_name='CNIC', help_text='Format: 12345-1234567-1')
    ntn = models.CharField(max_length=20, blank=True, verbose_name='NTN')
    strn = models.CharField(max_length=20, blank=True, verbose_name='STRN')

    # FBR IRIS Credentials
    fbr_username = models.CharField(max_length=20, blank=True, verbose_name='FBR Username')
    fbr_password = models.CharField(max_length=100, blank=True, verbose_name='FBR Password')

    # Business
    business_name = models.CharField(max_length=300, blank=True, verbose_name='Business Name')
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPE_CHOICES, default='individual', verbose_name='Business Type')

    # Contact
    mobile = models.CharField(max_length=15, verbose_name='Mobile Number')
    email = models.EmailField(blank=True, verbose_name='Email Address')
    address = models.TextField(blank=True, verbose_name='Address')

    # Status
    filer_status = models.CharField(max_length=20, choices=FILER_STATUS_CHOICES, default='non_filer', verbose_name='Filer Status')
    notes = models.TextField(blank=True, verbose_name='Notes')

    # Timestamps
    date_added = models.DateField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'

    def __str__(self):
        if self.business_name:
            return f'{self.name} — {self.business_name}'
        return self.name

    @property
    def balance_due(self):
        total_fee = sum(p.fee_charged for p in self.payments.all())
        total_paid = sum(p.amount_paid for p in self.payments.all())
        return total_fee - total_paid


class Service(models.Model):
    SERVICE_TYPE_CHOICES = [
        ('ntn_reg', 'NTN Registration'),
        ('strn_reg', 'STRN Registration'),
        ('income_tax_return', 'Income Tax Return Filing'),
        ('sales_tax_return', 'Sales Tax Return Filing'),
        ('pra_reg', 'PRA Registration'),
        ('srb_reg', 'SRB Registration'),
        ('kpra_reg', 'KPRA Registration'),
        ('bpra_reg', 'BPRA Registration'),
        ('secp_reg', 'Company Registration (SECP)'),
        ('appeal', 'Appeal / Notice Handling'),
        ('wealth_statement', 'Wealth Statement Filing'),
        ('other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='services')
    service_type = models.CharField(max_length=30, choices=SERVICE_TYPE_CHOICES, verbose_name='Service Type')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending', verbose_name='Status')
    start_date = models.DateField(verbose_name='Start Date')
    completion_date = models.DateField(null=True, blank=True, verbose_name='Completion Date')
    tax_year = models.CharField(max_length=10, blank=True, verbose_name='Tax Year', help_text='e.g. 2024, 2024-25')
    notes = models.TextField(blank=True, verbose_name='Notes')

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'Service'
        verbose_name_plural = 'Services'

    def __str__(self):
        return f'{self.get_service_type_display()} — {self.client.name}'


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('easypaisa', 'EasyPaisa'),
        ('jazzcash', 'JazzCash'),
        ('cheque', 'Cheque'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='payments')
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True, related_name='payments', verbose_name='Related Service')
    fee_charged = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Fee Charged (Rs.)')
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Amount Paid (Rs.)')
    payment_date = models.DateField(verbose_name='Payment Date')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash', verbose_name='Payment Method')
    notes = models.TextField(blank=True, verbose_name='Notes')

    class Meta:
        ordering = ['-payment_date']
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'

    def __str__(self):
        return f'{self.client.name} — Rs. {self.amount_paid} on {self.payment_date}'

    @property
    def balance(self):
        return self.fee_charged - self.amount_paid


class Document(models.Model):
    DOCUMENT_TYPE_CHOICES = [
        ('cnic', 'CNIC Copy'),
        ('ntn_cert', 'NTN Certificate'),
        ('strn_cert', 'STRN Certificate'),
        ('return', 'Tax Return'),
        ('bank_statement', 'Bank Statement'),
        ('utility_bill', 'Utility Bill'),
        ('rent_agreement', 'Rent Agreement'),
        ('other', 'Other'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPE_CHOICES, default='other', verbose_name='Document Type')
    title = models.CharField(max_length=200, verbose_name='Title')
    file = models.FileField(upload_to='client_documents/%Y/%m/', verbose_name='File')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.CharField(max_length=300, blank=True, verbose_name='Notes')

    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Document'
        verbose_name_plural = 'Documents'

    def __str__(self):
        return f'{self.client.name} — {self.title}'
