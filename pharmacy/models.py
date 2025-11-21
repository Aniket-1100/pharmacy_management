from django.db import models, transaction
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal

class Supplier(models.Model):
    # ...existing code...
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=15)
    email = models.EmailField()
    address = models.TextField()

    def __str__(self):
        return self.name


class Medicine(models.Model):
    # ...existing code...
    name = models.CharField(max_length=100)
    batch_no = models.CharField(max_length=50)
    manufacturer = models.CharField(max_length=100)
    expiry_date = models.DateField()
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} ({self.batch_no})"

    @property
    def is_low_stock(self):
        return self.quantity < 10


class Sale(models.Model):
    # ...existing code...
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    sold_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Sale - {self.medicine.name} - {self.quantity}"

    def save(self, *args, **kwargs):
        if self.quantity <= 0:
            raise ValidationError("Quantity must be positive.")

        with transaction.atomic():
            previous_sale = None
            if self.pk:
                previous_sale = Sale.objects.select_for_update().select_related('medicine').get(pk=self.pk)

            if previous_sale and previous_sale.medicine_id != self.medicine_id:
                # Restore stock on the old medicine when the sale is reassigned
                old_medicine = Medicine.objects.select_for_update().get(pk=previous_sale.medicine_id)
                old_medicine.quantity += previous_sale.quantity
                old_medicine.save()
                target_medicine = Medicine.objects.select_for_update().get(pk=self.medicine_id)
                delta = self.quantity
            else:
                target_medicine = Medicine.objects.select_for_update().get(pk=self.medicine_id)
                previous_qty = previous_sale.quantity if previous_sale else 0
                delta = self.quantity - previous_qty

            if delta > 0 and target_medicine.quantity < delta:
                raise ValidationError("Insufficient stock for this medicine.")

            target_medicine.quantity -= delta
            target_medicine.save()

            unit_price = Decimal(target_medicine.price)
            self.total_amount = (unit_price * Decimal(self.quantity)).quantize(Decimal('0.01'))
            super().save(*args, **kwargs)


class Alert(models.Model):
    # ...existing code...
    ALERT_TYPES = [
        ('low_stock', 'Low Stock'),
        ('expiry', 'Expiry Alert'),
    ]
    type = models.CharField(max_length=20, choices=ALERT_TYPES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.type} - {self.created_at.strftime('%Y-%m-%d')}"