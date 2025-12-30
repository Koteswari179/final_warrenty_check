from django import forms
from .models import Purchase

from django import forms
from .models import Purchase

class PurchaseForm(forms.ModelForm):
    purchase_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date'}),
        required=True
    )

    class Meta:
        model = Purchase
        fields = [
            'invoice_number',
            'purchase_company',
            'purchase_date',
            'invoice_file',
        ]

from django import forms
from .models import Sell

class SellForm(forms.ModelForm):
    class Meta:
        model = Sell
        fields = [
            "sell_invoice_number",
            "customer_name",
            "sell_date",
            "sell_invoice_file",
        ]
        widgets = {
    "sell_date": forms.DateInput(attrs={'type': 'date'}),
}



# forms.py
from django import forms
from .models import Purchase

# class UpdatePurchaseForm(forms.ModelForm):
#     serial_number = forms.CharField(max_length=255, required=True, label="Serial Number")
#     invoice_number = forms.CharField(max_length=100, required=False, label="Invoice Number")
#     invoice_file = forms.FileField(required=False, label="Invoice File")
#     warranty_years = forms.IntegerField(required=False, min_value=0, label="Warranty Years")


#     class Meta:
#         model = Purchase
#         fields = ['serial_number', 'invoice_number', 'invoice_file','warranty_years']

from django import forms
from .models import UpdatePurchase

class UpdatePurchaseForm(forms.ModelForm):
    class Meta:
        model = UpdatePurchase
        fields = ['serial_number', 'Purchase_update_invoice_number', 'warranty_years', 'invoice_file']
