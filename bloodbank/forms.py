from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user

class NotificationForm(forms.Form):
    recipient_email = forms.EmailField(label='Recipient Email', required=True)
    subject = forms.CharField(max_length=200, label='Subject', required=True)
    message = forms.CharField(widget=forms.Textarea(attrs={'rows': 6}), label='Message', required=True)

