"""
URL configuration for smart_chasier_app_back_end project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from cashier import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/login/', views.login_kasir, name='login_kasir'),
    path('api/products/', views.product_list, name='product_list'),
    path('api/products/create/', views.product_create, name='product_create'),
    path('api/transactions/', views.transaction_create, name='transaction_create'),
    path('api/transactions/<int:transaction_id>/', views.transaction_detail, name='transaction_detail'),
    path('api/transactions/<int:transaction_id>/pay/', views.transaction_pay, name='transaction_pay'),
    path('api/ai/top-products/', views.ai_top_products, name='ai_top_products'),
]
