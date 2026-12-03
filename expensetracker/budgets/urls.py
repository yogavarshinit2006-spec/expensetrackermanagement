from django.urls import path

from . import views

app_name = 'budgets'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('add/', views.budget_create, name='budget_create'),
    path('<int:pk>/edit/', views.budget_update, name='budget_update'),
    path('<int:pk>/delete/', views.budget_delete, name='budget_delete'),
]
