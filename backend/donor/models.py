from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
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
    
    # Donation tracking fields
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


class BloodInventory(models.Model):
    BLOOD_TYPES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    ]
    
    blood_type = models.CharField(max_length=3, choices=BLOOD_TYPES, unique=True)
    quantity_units = models.IntegerField(default=0)
    min_required = models.IntegerField(default=10)
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.blood_type}: {self.quantity_units} units"
    
    def is_low(self):
        return self.quantity_units < self.min_required


class EmergencyRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('matched', 'Matched'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
    ]
    
    hospital_name = models.CharField(max_length=200)
    patient_name = models.CharField(max_length=200)
    required_blood_type = models.CharField(max_length=3, choices=Donor.BLOOD_TYPES)
    quantity_needed = models.IntegerField(default=1)
    location_region = models.CharField(max_length=50)
    location_district = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Emergency: {self.required_blood_type} at {self.hospital_name}"


class UserProfile(models.Model):
    USER_ROLES = [
        ('donor', 'Donor'),
        ('staff', 'Hospital Staff'),
        ('admin', 'System Admin'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=USER_ROLES, default='donor')
    phone = models.CharField(max_length=15, blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"


class DonationRecord(models.Model):
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name='donations')
    donation_date = models.DateField(auto_now_add=True)
    blood_type_donated = models.CharField(max_length=3)
    hospital = models.CharField(max_length=200, blank=True, null=True)
    
    def __str__(self):
        return f"{self.donor.full_name} - {self.donation_date}"


# Auto-create profile when user is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.userprofile.save()