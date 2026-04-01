from django import forms
from .models import Donor

class DonorForm(forms.ModelForm):
    class Meta:
        model = Donor
        fields = ['name', 'email', 'phone', 'blood_type', 'date_of_birth', 'address', 'last_donation', 'is_active']