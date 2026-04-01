from django.contrib import admin
from .models import BloodRequest, Hospital, Patient

# Register your models here.

admin.site.register(BloodRequest)
admin.site.register(Hospital)
admin.site.register(Patient)
