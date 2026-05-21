import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blood_donation.settings')
django.setup()

from django.contrib.auth.models import User
from donor.models import Donor

print("=" * 60)
print("📊 ADD DONORS TO DATABASE")
print("=" * 60)

donors_data = [
    {'username': 'john_donor', 'name': 'John Mushi', 'blood': 'O+', 'phone': '0712345671'},
    {'username': 'sarah_donor', 'name': 'Sarah Peter', 'blood': 'A+', 'phone': '0712345672'},
    {'username': 'james_donor', 'name': 'James John', 'blood': 'O-', 'phone': '0712345673'},
    {'username': 'mary_donor', 'name': 'Mary Charles', 'blood': 'B+', 'phone': '0712345674'},
]

added_count = 0
for donor_data in donors_data:
    # Create or get user
    user, user_created = User.objects.get_or_create(
        username=donor_data['username'],
        defaults={
            'first_name': donor_data['name'].split()[0],
            'last_name': ' '.join(donor_data['name'].split()[1:]),
            'email': f"{donor_data['username']}@example.com"
        }
    )
    
    # Create or get donor
    donor, donor_created = Donor.objects.get_or_create(
        user=user,
        defaults={
            'blood_type': donor_data['blood'],
            'phone_number': donor_data['phone'],
            'sms_opt_in': True,
            'is_available': True,
        }
    )
    
    if donor_created:
        print(f"✅ Added: {donor_data['name']} - {donor_data['blood']} - {donor_data['phone']}")
        added_count += 1
    else:
        print(f"⏭️ Already exists: {donor_data['name']}")

print("\n" + "=" * 60)
print(f"📊 SUMMARY: {added_count} new donors added")
print("=" * 60)