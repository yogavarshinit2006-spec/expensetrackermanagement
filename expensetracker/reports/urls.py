from django.urls import path

from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('transactions/', views.transaction_list, name='transactions'),
    path('transactions/add/', views.transaction_create, name='transaction_create'),
    path(
        'transactions/<int:pk>/edit/',
        views.transaction_update,
        name='transaction_update',
    ),
    path(
        'transactions/<int:pk>/delete/',
        views.transaction_delete,
        name='transaction_delete',
    ),
    path('export/csv/', views.export_csv, name='export_csv'),
]
