from django.db import models

# Create your models here.

class BloodStock(models.Model):
    blood_type = models.CharField(max_length=3, choices=[
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ], unique=True)
    units_available = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)
    expiry_date = models.DateField(null=True, blank=True)  # For blood units

    def __str__(self):
        return f"{self.blood_type} - {self.units_available} units"

class BloodTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('donation', 'Donation'),
        ('issue', 'Issue to Patient'),
        ('receive', 'Receive from Donor'),
        ('discard', 'Discard Expired'),
    ]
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
    units = models.PositiveIntegerField()
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    date = models.DateTimeField(auto_now_add=True)
    donor = models.ForeignKey('donors.Donor', on_delete=models.SET_NULL, null=True, blank=True)
    patient = models.ForeignKey('requests.Patient', on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.blood_type} - {self.units} units"
