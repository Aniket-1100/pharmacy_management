from django.contrib import admin
from .models import Supplier, Medicine, Sale, Alert

@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'contact', 'email')

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'batch_no', 'expiry_date', 'quantity', 'supplier')
    list_filter = ('supplier', 'expiry_date')

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('id', 'medicine', 'quantity', 'total_amount', 'sold_by', 'date')
    readonly_fields = ('total_amount', 'date')

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'type', 'message', 'created_at')
    readonly_fields = ('created_at',)