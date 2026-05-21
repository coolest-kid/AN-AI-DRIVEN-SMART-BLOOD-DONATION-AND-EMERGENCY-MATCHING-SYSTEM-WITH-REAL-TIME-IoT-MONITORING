from django.db import models
from datetime import date, timedelta

class Donor(models.Model):
    BLOOD_TYPES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]
    
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15, unique=True)
    blood_type = models.CharField(max_length=3, choices=BLOOD_TYPES)
    region = models.CharField(max_length=50)
    district = models.CharField(max_length=100)
    is_eligible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # NEW FIELDS FOR DONATION TRACKING
    total_donations = models.IntegerField(default=0)
    last_donation_date = models.DateField(null=True, blank=True)
    first_donation_date = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.full_name} - {self.blood_type}"
    
    def can_donate_again(self):
        if not self.last_donation_date:
            return True
        next_date = self.last_donation_date + timedelta(days=90)
        return date.today() >= next_date
    
    def days_until_eligible(self):
        if not self.last_donation_date:
            return 0
        next_date = self.last_donation_date + timedelta(days=90)
        diff = (next_date - date.today()).days
        return max(0, diff)


class DonationRecord(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
    donation_date = models.DateField(auto_now_add=True)
    blood_type_donated = models.CharField(max_length=3)
    hospital = models.CharField(max_length=200, blank=True, null=True)
    
    def __str__(self):
        return f"{self.donor.full_name} - {self.donation_date}"