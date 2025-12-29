from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404

from .models import Product, Transaction, TransactionItem
from .serializers import (
    ProductSerializer,
    TransactionCreateSerializer,
    TransactionDetailSerializer,
    TransactionResponseSerializer,
    PaymentSerializer
)


# Login Kasir
@api_view(['POST'])
@permission_classes([AllowAny])
def login_kasir(request):
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username is None or password is None:
        return Response({'error': 'Username dan password diperlukan'}, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    
    if user is None:
        return Response({'error': 'Username atau password salah'}, status=status.HTTP_401_UNAUTHORIZED)
    
    # Generate JWT token
    from rest_framework_simplejwt.tokens import RefreshToken
    
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'token': str(refresh.access_token)
    }, status=status.HTTP_200_OK)


# List Produk
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def product_list(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# Tambah Produk
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def product_create(request):
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Buat Transaksi Baru
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def transaction_create(request):
    serializer = TransactionCreateSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        transaction = serializer.save()
        
        # Return response in the format specified in the documentation
        response_serializer = TransactionResponseSerializer(transaction)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Detail Transaksi
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def transaction_detail(request, transaction_id):
    try:
        transaction = Transaction.objects.get(transaction_id=transaction_id)
        serializer = TransactionDetailSerializer(transaction)
        
        # Format response according to documentation
        data = {
            'id': transaction.transaction_id,
            'total': transaction.total,
            'paid': transaction.paid,
            'change': transaction.change,
            'created_at': transaction.created_at.strftime('%Y-%m-%d %H:%M'),
            'items': serializer.data['items']
        }
        
        return Response(data, status=status.HTTP_200_OK)
    except Transaction.DoesNotExist:
        return Response({'error': 'Transaksi tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)


# Bayar Transaksi
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def transaction_pay(request, transaction_id):
    try:
        transaction = Transaction.objects.get(transaction_id=transaction_id)
        serializer = PaymentSerializer(transaction, data=request.data)
        
        if serializer.is_valid():
            serializer.save()
            
            return Response({
                'message': 'Pembayaran berhasil',
                'total': transaction.total,
                'paid': transaction.paid,
                'change': transaction.change
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except Transaction.DoesNotExist:
        return Response({'error': 'Transaksi tidak ditemukan'}, status=status.HTTP_404_NOT_FOUND)


# AI Insight - Top Products
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ai_top_products(request):
    """
    Get top selling products based on transaction data
    """
    from django.db.models import Sum, Count
    from datetime import datetime, timedelta
    
    # Get period from query params, default to 30 days
    period_days = request.GET.get('days', '30')
    try:
        period_days = int(period_days)
    except ValueError:
        period_days = 30
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=period_days)
    
    # Aggregate transaction items by product
    top_products_data = TransactionItem.objects.filter(
        transaction__created_at__range=[start_date, end_date]
    ).values(
        'product__id', 'product__name'
    ).annotate(
        total_sold=Sum('qty'),
        total_revenue=Sum('subtotal')
    ).order_by('-total_sold')[:10]  # Top 10 products
    
    # Format response data
    period_text = f"{period_days} days"
    if period_days == 30:
        period_text = "30 days"
    elif period_days == 7:
        period_text = "7 days"
    elif period_days == 1:
        period_text = "1 day"
    
    top_products_list = []
    for item in top_products_data:
        top_products_list.append({
            'product_id': item['product__id'],
            'product_name': item['product__name'],
            'total_sold': item['total_sold'],
            'total_revenue': item['total_revenue']
        })
    
    response_data = {
        'period': period_text,
        'top_products': top_products_list
    }
    
    return Response(response_data, status=status.HTTP_200_OK)
