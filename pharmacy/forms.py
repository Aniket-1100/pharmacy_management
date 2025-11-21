from django import forms
from .models import Medicine, Supplier, Sale

class MedicineForm(forms.ModelForm):
    class Meta:
        model = Medicine
        fields = '__all__'

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = '__all__'

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['medicine', 'quantity']

    def clean_quantity(self):
        q = self.cleaned_data.get('quantity')
        if q is None or q <= 0:
            raise forms.ValidationError("Quantity must be greater than zero.")
        medicine = self.cleaned_data.get('medicine')
        if medicine and q > medicine.quantity:
            raise forms.ValidationError(f"Not enough stock. Available: {medicine.quantity}")
        return q