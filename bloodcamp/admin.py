from django.contrib import admin
from .models import BloodCamp

@admin.register(BloodCamp)
class BloodCampAdmin(admin.ModelAdmin):
    list_display = ['name', 'location', 'date', 'status', 'target_donors', 'actual_donors']
    list_filter = ['status', 'date', 'location']
    search_fields = ['name', 'location', 'organized_by']
    date_hierarchy = 'date'
    ordering = ['-date']

