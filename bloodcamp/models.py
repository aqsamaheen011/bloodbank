from django.db import models
from django.contrib.auth.models import User

class BloodCamp(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('upcoming', 'Upcoming'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    name = models.CharField(max_length=200, help_text="e.g., Summer Blood Donation Drive")
    location = models.CharField(max_length=200, help_text="City/Area/Venue")
    date = models.DateField(help_text="Date of the blood camp")
    target_donors = models.PositiveIntegerField(default=0, help_text="Target number of donors")
    actual_donors = models.PositiveIntegerField(default=0, help_text="Actual donors registered/attended")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planned')
    organized_by = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', 'status']

    def __str__(self):
        return f"{self.name} - {self.location} ({self.get_status_display()})"

