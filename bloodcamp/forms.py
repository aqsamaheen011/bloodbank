from django import forms
from .models import BloodCamp

class BloodCampForm(forms.ModelForm):
    class Meta:
        model = BloodCamp
        fields = ['name', 'location', 'date', 'target_donors', 'actual_donors', 'status', 'organized_by', 'notes']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }

