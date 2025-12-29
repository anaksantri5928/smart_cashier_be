from rest_framework import serializers
from .models import Product, Transaction, TransactionItem
from django.contrib.auth.models import User


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'stock']


class TransactionItemSerializer(serializers.ModelSerializer):
    product = serializers.StringRelatedField(read_only=True)
    
    class Meta:
        model = TransactionItem
        fields = ['product', 'qty', 'price', 'subtotal']


class TransactionCreateSerializer(serializers.Serializer):
    items = serializers.ListField(
        child=serializers.DictField(child=serializers.IntegerField())
    )
    
    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError("Items list cannot be empty")
        
        for item in value:
            if 'product_id' not in item or 'qty' not in item:
                raise serializers.ValidationError("Each item must have 'product_id' and 'qty'")
            if item['qty'] <= 0:
                raise serializers.ValidationError("Quantity must be positive")
        
        return value
    
    def create(self, validated_data):
        items_data = validated_data['items']
        user = self.context['request'].user
        
        # Create transaction
        transaction = Transaction.objects.create(created_by=user, total=0)
        total = 0
        
        for item_data in items_data:
            try:
                product = Product.objects.get(id=item_data['product_id'])
                qty = item_data['qty']
                
                # Check stock
                if product.stock < qty:
                    raise serializers.ValidationError(f"Stok {product.name} tidak mencukupi")
                
                # Create transaction item
                transaction_item = TransactionItem.objects.create(
                    transaction=transaction,
                    product=product,
                    qty=qty,
                    price=product.price
                )
                
                total += transaction_item.subtotal
                
                # Update product stock
                product.stock -= qty
                product.save()
                
            except Product.DoesNotExist:
                raise serializers.ValidationError(f"Product dengan ID {item_data['product_id']} tidak ditemukan")
        
        transaction.total = total
        transaction.save()
        
        return transaction


class TransactionDetailSerializer(serializers.ModelSerializer):
    items = TransactionItemSerializer(source='transactionitem_set', many=True, read_only=True)
    
    class Meta:
        model = Transaction
        fields = ['transaction_id', 'total', 'paid', 'change', 'items', 'created_at']


class TransactionResponseSerializer(serializers.ModelSerializer):
    items = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = ['transaction_id', 'total', 'items']
    
    def get_items(self, obj):
        items = []
        for transaction_item in obj.transactionitem_set.all():
            items.append({
                'product': transaction_item.product.name,
                'qty': transaction_item.qty,
                'price': transaction_item.price,
                'subtotal': transaction_item.subtotal
            })
        return items


class PaymentSerializer(serializers.Serializer):
    paid = serializers.DecimalField(max_digits=10, decimal_places=0)
    
    def validate_paid(self, value):
        if value <= 0:
            raise serializers.ValidationError("Pembayaran harus lebih dari 0")
        return value
    
    def update(self, instance, validated_data):
        paid = validated_data['paid']
        
        if paid < instance.total:
            raise serializers.ValidationError("Uang pembayaran kurang")
        
        instance.paid = paid
        instance.change = paid - instance.total
        instance.save()
        
        return instance