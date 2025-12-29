from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
import decimal


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=0, validators=[MinValueValidator(decimal.Decimal('0'))])
    stock = models.IntegerField(validators=[MinValueValidator(0)])
    
    def __str__(self):
        return self.name


class Transaction(models.Model):
    transaction_id = models.AutoField(primary_key=True)
    total = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    paid = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True)
    change = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"Transaction {self.transaction_id}"
    
    def calculate_total(self):
        """Calculate total from transaction items"""
        total = decimal.Decimal('0')
        for item in self.transactionitem_set.all():
            total += item.subtotal
        self.total = total
        return total


class TransactionItem(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    qty = models.IntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=0)
    
    def save(self, *args, **kwargs):
        """Calculate subtotal when saving"""
        self.subtotal = self.qty * self.price
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.product.name} x {self.qty}"
