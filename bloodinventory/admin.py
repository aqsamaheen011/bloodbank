from django.contrib import admin
from .models import BloodStock, BloodTransaction

# Register your models here.

admin.site.register(BloodStock)
admin.site.register(BloodTransaction)
