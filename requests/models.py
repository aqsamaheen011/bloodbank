from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum

# Create your models here.

class Hospital(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name

class Patient(models.Model):
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    blood_type = models.CharField(max_length=3, choices=[
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ])
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE)
    medical_history = models.TextField(blank=True)

    def __str__(self):
        return self.name

class BloodRequest(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, null=True, blank=True)
    requester_name = models.CharField(max_length=100)
    requester_email = models.EmailField()
    requester_phone = models.CharField(max_length=15)
    blood_type = models.CharField(max_length=3, choices=[
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ])
    units_needed = models.PositiveIntegerField()
    hospital_name = models.CharField(max_length=100)
    urgency = models.CharField(max_length=10, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ])
    emergency = models.BooleanField(default=False)
    request_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
    ], default='pending')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.requester_name} - {self.blood_type} - {self.status}"

    def can_fulfill(self):
        from bloodinventory.models import BloodStock
        total_available = BloodStock.objects.filter(
            blood_type=self.blood_type
        ).aggregate(
            total=models.Sum('units_available')
        )['total'] or 0
        return total_available >= self.units_needed

    @property
    def is_critical(self):
        return self.emergency and self.urgency == 'critical'

