import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blood_donation.settings')
django.setup()

from sms_service import TelerivetSMSService
from donor.models import Donor

print("=" * 60)
print("🚨 EMERGENCY BLOOD ALERT SYSTEM 🚨")
print("=" * 60)

# Get blood type from user
blood_type = input("\nEnter blood type needed (e.g., O+, A-, B+): ").upper()

# Find donors with matching blood type
donors = Donor.objects.filter(
    blood_type=blood_type,
    phone_number__isnull=False,
    sms_opt_in=True,
    is_available=True
).exclude(phone_number='')

if not donors.exists():
    print(f"\n❌ No donors found with blood type {blood_type}")
    print("   Please add donors in admin panel first.")
else:
    print(f"\n📊 Found {donors.count()} donor(s) with blood type {blood_type}")
    
    hospital = input("🏥 Hospital name: ")
    location = input("📍 Hospital location: ")
    
    print("\n" + "-" * 60)
    print("📱 Sending emergency alerts...")
    print("-" * 60)
    
    sms = TelerivetSMSService()
    success_count = 0
    fail_count = 0
    
    message = f"""🚨 DHARURA YA DAMU! 🚨

Damu ya aina {blood_type} inahitajika haraka.

🏥 Hospitali: {hospital}
📍 Mahali: {location}

Tafadhali wasiliana na hospitali mara moja.

🩸 Msaada wako unaweza kuokoa maisha!"""
    
    for donor in donors:
        donor_name = donor.user.get_full_name() or donor.user.username
        phone = donor.phone_number
        
        print(f"\n📱 Alerting: {donor_name} ({phone})")
        
        result = sms.send_sms(phone, message)
        
        if result.get('success'):
            print(f"   ✅ Sent! Message ID: {result.get('message_id')}")
            success_count += 1
        else:
            print(f"   ❌ Failed: {result.get('error')}")
            fail_count += 1
    
    print("\n" + "=" * 60)
    print(f"📊 EMERGENCY ALERT COMPLETE:")
    print(f"   ✅ Successfully alerted: {success_count} donor(s)")
    print(f"   ❌ Failed: {fail_count} donor(s)")
    print("=" * 60)

print("\n💡 Check your phone - donors should receive this emergency alert!")