from django.urls import path
from . import views

urlpatterns = [
    # Pages
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register_view, name='register'),

    # REST API endpoints
    path('api/expenses/', views.api_expenses, name='api_expenses'),
    path('api/expenses/<int:pk>/', views.api_expense_detail, name='api_expense_detail'),
    path('api/summary/', views.api_summary, name='api_summary'),
    path('api/categories/', views.api_categories, name='api_categories'),
]
