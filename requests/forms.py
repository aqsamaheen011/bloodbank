from django import forms
from .models import BloodRequest, Patient

class BloodRequestForm(forms.ModelForm):
    class Meta:
        model = BloodRequest
        fields = ['patient', 'requester_name', 'requester_email', 'requester_phone', 'blood_type', 'units_needed', 'hospital_name', 'urgency', 'emergency', 'notes']

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'age', 'blood_type', 'hospital', 'medical_history']