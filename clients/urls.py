from django.urls import path
from . import views
from .client_views import client_list, client_detail, client_create, client_edit, client_delete, client_search_api, client_export_excel, iris_login, client_creds_api, client_add_api
from .service_payment_views import (
    service_list, service_create, service_edit, service_delete,
    payment_list, payment_create, payment_edit, payment_delete,
)
from .document_views import document_list, document_create, document_edit, document_delete

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('shutdown/', views.shutdown_view, name='shutdown'),
    path('', views.dashboard, name='dashboard'),

    # Clients
    path('clients/search/', client_search_api, name='client_search_api'),
    path('clients/export/', client_export_excel, name='client_export_excel'),
    path('clients/', client_list, name='client_list'),
    path('clients/add/', client_create, name='client_create'),
    path('clients/<int:pk>/', client_detail, name='client_detail'),
    path('clients/<int:pk>/edit/', client_edit, name='client_edit'),
    path('clients/<int:pk>/delete/', client_delete, name='client_delete'),
    path('clients/<int:pk>/iris-login/', iris_login, name='iris_login'),
    path('clients/<int:pk>/creds/', client_creds_api, name='client_creds_api'),
    path('clients/add-api/', client_add_api, name='client_add_api'),

    # Services
    path('services/', service_list, name='service_list'),
    path('services/add/', service_create, name='service_create'),
    path('services/<int:pk>/edit/', service_edit, name='service_edit'),
    path('services/<int:pk>/delete/', service_delete, name='service_delete'),

    # Payments
    path('payments/', payment_list, name='payment_list'),
    path('payments/add/', payment_create, name='payment_create'),
    path('payments/<int:pk>/edit/', payment_edit, name='payment_edit'),
    path('payments/<int:pk>/delete/', payment_delete, name='payment_delete'),

    # Documents
    path('documents/', document_list, name='document_list'),
    path('documents/upload/', document_create, name='document_create'),
    path('documents/<int:pk>/edit/', document_edit, name='document_edit'),
    path('documents/<int:pk>/delete/', document_delete, name='document_delete'),
]
