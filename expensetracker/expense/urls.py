from django.urls import path

from . import views

app_name = 'expense'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('expenses/', views.expense_list, name='list'),
    path('expenses/add/', views.expense_create, name='create'),
    path('expenses/<int:pk>/edit/', views.expense_update, name='update'),
    path('expenses/<int:pk>/delete/', views.expense_delete, name='delete'),
    path('expenses/export/', views.expense_export, name='export'),
]
