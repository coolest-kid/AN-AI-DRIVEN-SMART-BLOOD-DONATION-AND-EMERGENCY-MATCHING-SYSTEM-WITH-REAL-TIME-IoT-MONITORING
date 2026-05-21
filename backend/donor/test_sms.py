import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blood_donation.settings')
django.setup()

from sms_service import TelerivetSMSService
from donor.models import Donor

print("=" * 60)
print("Sending SMS to ALL Registered Donors")
print("=" * 60)

# YOUR Donor model uses: phone, full_name, blood_type (NOT phone_number, sms_opt_in)
donors = Donor.objects.filter(
    phone__isnull=False
).exclude(phone='')

if not donors.exists():
    print("\n❌ No donors found. Please add donors in admin panel first.")
    print("   Go to: http://127.0.0.1:8000/admin")
else:
    print(f"\n📊 Found {donors.count()} donor(s)")
    print("-" * 60)
    
    sms = TelerivetSMSService()
    success_count = 0
    fail_count = 0
    
    for donor in donors:
        donor_name = donor.full_name  # YOUR field is 'full_name'
        phone = donor.phone           # YOUR field is 'phone'
        
        print(f"\n📱 Sending to: {donor_name}")
        print(f"   Phone: {phone}")
        print(f"   Blood Type: {donor.blood_type}")
        
        # Customize message for each donor
        message = f"""🩸 Asante {donor_name} for being a blood donor!

You are now registered to receive emergency alerts.
Blood Type: {donor.blood_type}

Tuko pamoja kuokoa maisha!"""
        
        result = sms.send_sms(phone, message)
        
        if result.get('success'):
            print(f"   ✅ Sent! Message ID: {result.get('message_id')}")
            success_count += 1
        else:
            print(f"   ❌ Failed: {result.get('error')}")
            fail_count += 1
    
    print("\n" + "=" * 60)
    print(f"📊 SUMMARY: {success_count} sent successfully, {fail_count} failed")
    print("=" * 60)