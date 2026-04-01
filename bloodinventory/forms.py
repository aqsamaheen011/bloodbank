from django import forms
from .models import BloodStock

class BloodStockForm(forms.ModelForm):
    class Meta:
        model = BloodStock
        fields = ['blood_type', 'units_available', 'expiry_date']