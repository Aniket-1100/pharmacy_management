from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages
from django.urls import reverse
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from .models import Medicine, Supplier, Sale, Alert
from .forms import MedicineForm, SupplierForm, SaleForm

def dashboard(request):
    total_medicines = Medicine.objects.count()
    low_stock = Medicine.objects.filter(quantity__lt=10).count()
    expired = Medicine.objects.filter(expiry_date__lt=timezone.now().date()).count()
    total_sales = Sale.objects.count()
    total_revenue = Sale.objects.aggregate(total=Sum('total_amount'))['total'] or 0

    sales_by_month = list(
        Sale.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total=Sum('total_amount'))
        .order_by('month')
    )
    chart_labels = [entry['month'].strftime('%b %Y') if entry['month'] else 'Unknown'
                    for entry in sales_by_month]
    chart_totals = [float(entry['total'] or 0) for entry in sales_by_month]

    top_medicines = list(
        Sale.objects
        .values('medicine__name')
        .annotate(total_quantity=Sum('quantity'), total_amount=Sum('total_amount'))
        .order_by('-total_quantity')[:5]
    )
    top_medicines_labels = [entry['medicine__name'] for entry in top_medicines]
    top_medicines_quantities = [int(entry['total_quantity'] or 0) for entry in top_medicines]

    inventory_by_supplier = list(
        Medicine.objects
        .values('supplier__name')
        .annotate(total_quantity=Sum('quantity'))
        .order_by('-total_quantity')
    )
    supplier_labels = [entry['supplier__name'] or 'Unknown' for entry in inventory_by_supplier]
    supplier_quantities = [int(entry['total_quantity'] or 0) for entry in inventory_by_supplier]

    recent_sales = (
        Sale.objects
        .select_related('medicine', 'sold_by')
        .order_by('-date')[:6]
    )

    context = {
        'total_medicines': total_medicines,
        'low_stock': low_stock,
        'expired': expired,
        'total_sales': total_sales,
        'total_revenue': float(total_revenue),
        'sales_sum': sales_by_month,
        'chart_labels': chart_labels,
        'chart_totals': chart_totals,
        'top_medicines_labels': top_medicines_labels,
        'top_medicines_quantities': top_medicines_quantities,
        'supplier_labels': supplier_labels,
        'supplier_quantities': supplier_quantities,
        'recent_sales': recent_sales,
    }
    return render(request, 'pharmacy/dashboard.html', context)

# Medicines CRUD
def medicines(request):
    medicines = Medicine.objects.select_related('supplier').all()
    return render(request, 'pharmacy/medicines.html', {'medicines': medicines})

def add_medicine(request):
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicine added.")
            return redirect('medicines')
    else:
        form = MedicineForm()
    return render(request, 'pharmacy/medicine_form.html', {'form': form, 'title': 'Add Medicine'})

def edit_medicine(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=med)
        if form.is_valid():
            form.save()
            messages.success(request, "Medicine updated.")
            return redirect('medicines')
    else:
        form = MedicineForm(instance=med)
    return render(request, 'pharmacy/medicine_form.html', {'form': form, 'title': 'Edit Medicine'})

def delete_medicine(request, pk):
    med = get_object_or_404(Medicine, pk=pk)
    if request.method == 'POST':
        med.delete()
        messages.success(request, "Medicine deleted.")
        return redirect('medicines')
    return render(request, 'pharmacy/confirm_delete.html', {
        'object': med,
        'type': 'Medicine',
        'cancel_url': 'medicines',
    })

# Suppliers CRUD
def suppliers(request):
    suppliers = Supplier.objects.all()
    return render(request, 'pharmacy/suppliers.html', {'suppliers': suppliers})

def add_supplier(request):
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier added.")
            return redirect('suppliers')
    else:
        form = SupplierForm()
    return render(request, 'pharmacy/supplier_form.html', {'form': form, 'title': 'Add Supplier'})

def edit_supplier(request, pk):
    sup = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=sup)
        if form.is_valid():
            form.save()
            messages.success(request, "Supplier updated.")
            return redirect('suppliers')
    else:
        form = SupplierForm(instance=sup)
    return render(request, 'pharmacy/supplier_form.html', {'form': form, 'title': 'Edit Supplier'})

def delete_supplier(request, pk):
    sup = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        sup.delete()
        messages.success(request, "Supplier deleted.")
        return redirect('suppliers')
    return render(request, 'pharmacy/confirm_delete.html', {
        'object': sup,
        'type': 'Supplier',
        'cancel_url': 'suppliers',
    })

# Sales list and create
def sales(request):
    sales = Sale.objects.select_related('medicine', 'sold_by').all().order_by('-date')
    return render(request, 'pharmacy/sales.html', {'sales': sales})

def add_sale(request):
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.sold_by = request.user if request.user.is_authenticated else None
            try:
                sale.save()
                messages.success(request, "Sale recorded.")
                return redirect('sales')
            except ValidationError as e:
                form.add_error(None, e)
    else:
        form = SaleForm()
    return render(request, 'pharmacy/sale_form.html', {'form': form, 'title': 'Record Sale'})

# Alerts - persisted + ephemeral
def alerts(request):
    persisted = Alert.objects.order_by('-created_at')
    low = Medicine.objects.filter(quantity__lt=10)
    expired = Medicine.objects.filter(expiry_date__lt=timezone.now().date())
    ephemeral = []
    for m in low:
        ephemeral.append({'type': 'low_stock', 'message': f"{m.name} low ({m.quantity})", 'created_at': None})
    for m in expired:
        ephemeral.append({'type': 'expiry', 'message': f"{m.name} expired on {m.expiry_date}", 'created_at': None})
    return render(request, 'pharmacy/alerts.html', {'alerts': persisted, 'ephemeral': ephemeral})