from django.db import models

# Create your models here.

class Donor(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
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
    date_of_birth = models.DateField()
    address = models.TextField()
    last_donation = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Donation(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE)
    donation_date = models.DateField()
    units_donated = models.PositiveIntegerField()
    blood_type = models.CharField(max_length=3)  # Should match donor's blood_type
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.donor.name} - {self.donation_date}"
