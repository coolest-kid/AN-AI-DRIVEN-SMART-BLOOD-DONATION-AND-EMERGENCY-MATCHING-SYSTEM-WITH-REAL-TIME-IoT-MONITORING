from .sms_service import TelerivetSMSService
from datetime import date
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
import json
from .models import Donor, BloodInventory, EmergencyRequest, UserProfile, DonationRecord


# ========== ROLE CHECK FUNCTIONS ==========

def is_staff(user):
    """Check if user is staff or admin"""
    if not user.is_authenticated:
        return False
    if hasattr(user, 'userprofile') and user.userprofile:
        return user.userprofile.role in ['staff', 'admin']
    return user.is_superuser

def is_admin(user):
    """Check if user is admin"""
    if not user.is_authenticated:
        return False
    if hasattr(user, 'userprofile') and user.userprofile:
        return user.userprofile.role == 'admin'
    return user.is_superuser


# ========== PUBLIC PAGE VIEWS ==========

def index_page(request):
    return render(request, 'donor/index.html')

def landing_page(request):
    """Landing page / Homepage"""
    return render(request, 'donor/landing.html', {'user': request.user})

def register_page(request):
    """Display the donor registration page"""
    return render(request, 'donor/register.html')

def blood_stock_page(request):
    """Public page showing blood stock availability"""
    return render(request, 'donor/blood_stock.html')

def donor_dashboard(request):
    """Donor dashboard for checking personal information"""
    return render(request, 'donor/donor_dashboard.html')

def emergency_page(request):
    """Display the emergency blood request page"""
    return render(request, 'donor/emergency.html')

def chatbot_page(request):
    """Display Swahili-English conversational agent"""
    return render(request, 'donor/chatbot.html')


# ========== STAFF/ADMIN PAGE VIEWS ==========

@login_required(login_url='/donor/login/')
def staff_dashboard(request):
    """Staff dashboard page - requires login"""
    return render(request, 'donor/staff_dashboard.html')

@login_required(login_url='/donor/login/')
@user_passes_test(is_staff, login_url='/donor/login/')
def hospital_dashboard(request):
    """Hospital dashboard - Staff/Admin only"""
    return render(request, 'donor/hospital_dashboard.html')

@login_required(login_url='/donor/login/')
@user_passes_test(is_staff, login_url='/donor/login/')
def emergency_history(request):
    """Emergency history - Staff/Admin only"""
    return render(request, 'donor/emergency_history.html')

@login_required(login_url='/donor/login/')
@user_passes_test(is_staff, login_url='/donor/login/')
def staff_donor_search(request):
    """Staff can search all donors for emergency matching"""
    return render(request, 'donor/staff_donor_search.html')


# ========== LOGIN/LOGOUT VIEWS ==========

def login_page(request):
    """Login page with next parameter redirect"""
    next_url = request.GET.get('next', '/')
    
    if request.user.is_authenticated:
        return redirect(next_url)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        next_url = request.POST.get('next') or request.GET.get('next', '/')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            auth_login(request, user)
            return redirect(next_url)
        else:
            return render(request, 'donor/login.html', {'error': 'Invalid credentials', 'next': next_url})
    
    return render(request, 'donor/login.html', {'next': next_url})

def logout_page(request):
    """Logout user and redirect to landing page"""
    auth_logout(request)
    return redirect('/')


# ========== API ENDPOINTS ==========

@csrf_exempt
@require_http_methods(["POST"])
def api_register_donor(request):
    """API endpoint for donor registration"""
    try:
        data = json.loads(request.body)
        print("Received data:", data)
        
        phone = data.get('phone', '')
        full_name = data.get('full_name', '')
        blood_type = data.get('blood_type', '')
        region = data.get('region', '')
        district = data.get('district', '')
        
        if not phone or not full_name or not blood_type:
            return JsonResponse({
                'status': 'error',
                'message_sw': 'Tafadhali jaza sehemu zote zinazohitajika.',
                'message_en': 'Please fill all required fields.'
            }, status=400)
        
        if Donor.objects.filter(phone=phone).exists():
            return JsonResponse({
                'status': 'error',
                'message_sw': 'Namba hii ya simu tayari imesajiliwa!',
                'message_en': 'This phone number is already registered!'
            }, status=400)
        
        donor = Donor.objects.create(
            full_name=full_name,
            phone=phone,
            blood_type=blood_type,
            region=region,
            district=district,
            is_eligible=data.get('is_eligible', True),
            total_donations=0,
            last_donation_date=None,
            first_donation_date=None
        )
        
        return JsonResponse({
            'status': 'success',
            'message_sw': '✅ Umefanikiwa kujisajili! Asante kwa kujitolea!',
            'donor_id': donor.id
        }, status=201)
        
    except Exception as e:
        print("Error:", str(e))
        return JsonResponse({
            'status': 'error',
            'message_sw': 'Hitilafu imetokea. Tafadhali jaribu tena.'
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def api_emergency_request(request):
    """Emergency blood request with AI donor matching and SMS alerts"""
    try:
        data = json.loads(request.body)
        
        emergency = EmergencyRequest.objects.create(
            hospital_name=data['hospital_name'],
            patient_name=data['patient_name'],
            required_blood_type=data['required_blood_type'],
            quantity_needed=data.get('quantity_needed', 1),
            location_region=data['region'],
            location_district=data['district']
        )
        
        matching_donors = find_matching_donors(
            data['required_blood_type'],
            data['region'],
            data['district']
        )
        
        # ========== SEND SMS TO MATCHING DONORS ==========
        sms_service = TelerivetSMSService()
        sms_sent_count = 0
        
        for donor in matching_donors[:5]:
            message = f"""🚨 DHARURA YA DAMU! 🚨

Hospital: {data['hospital_name']}
Mgonjwa: {data['patient_name']}
Aina ya Damu: {data['required_blood_type']}

Tafadhali wasili hospitali haraka.

Mungu abariki uhai wako!"""
            
            result = sms_service.send_sms(donor.phone, message)
            if result.get('success'):
                sms_sent_count += 1
                print(f"SMS sent to {donor.phone}")
            else:
                print(f"SMS failed to {donor.phone}: {result.get('error')}")
        # ========== END SMS SECTION ==========
        
        donor_list = [{
            'name': d.full_name,
            'phone': d.phone,
            'blood_type': d.blood_type,
            'region': d.region,
            'district': d.district
        } for d in matching_donors]
        
        return JsonResponse({
            'status': 'success',
            'emergency_id': emergency.id,
            'message_sw': f'Dharura imetumwa! Wachangiaji {len(matching_donors)} wamepatikana. SMS zimetumwa kwa {sms_sent_count} wachangiaji.',
            'matching_donors': donor_list,
            'sms_sent': sms_sent_count
        }, status=201)
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)


@require_http_methods(["GET"])
def api_get_donors(request):
    """API endpoint - staff only can see all donors"""
    if not is_staff(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    donors = Donor.objects.all().values('id', 'full_name', 'phone', 'blood_type', 'region', 'district', 'is_eligible')
    return JsonResponse(list(donors), safe=False)


@require_http_methods(["GET"])
def api_get_inventory(request):
    """API endpoint - public, anyone can see blood stock levels"""
    inventory = BloodInventory.objects.all().values('blood_type', 'quantity_units', 'min_required')
    return JsonResponse(list(inventory), safe=False)


@require_http_methods(["GET"])
def api_get_emergencies(request):
    """API endpoint - staff only to see all emergency requests"""
    if not is_staff(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    emergencies = EmergencyRequest.objects.all().order_by('-created_at').values(
        'id', 'hospital_name', 'patient_name', 'required_blood_type', 
        'quantity_needed', 'status', 'created_at', 'location_region', 'location_district'
    )
    return JsonResponse(list(emergencies), safe=False)


@require_http_methods(["GET"])
def api_get_donor_by_phone(request):
    """API endpoint - search donor by phone number"""
    phone = request.GET.get('phone', '')
    donor = Donor.objects.filter(phone=phone).values(
        'id', 'full_name', 'phone', 'blood_type', 'region', 'district', 'is_eligible','total_donations','first_donation_date','last_donation_date'
    ).first()
    
    if donor:
        return JsonResponse(donor, safe=False)
    return JsonResponse({'error': 'Donor not found'}, status=404)


@login_required
def api_user_info(request):
    """Get current user's role"""
    role = 'donor'
    if hasattr(request.user, 'userprofile') and request.user.userprofile:
        role = request.user.userprofile.role
    elif request.user.is_superuser:
        role = 'admin'
    elif request.user.is_staff:
        role = 'staff'
    
    return JsonResponse({
        'username': request.user.username,
        'role': role,
        'is_authenticated': True
    })


@csrf_exempt
@require_http_methods(["POST"])
def api_record_donation(request):
    """Record a donation for a donor (staff only)"""
    if not is_staff(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=401)
    
    try:
        data = json.loads(request.body)
        donor = Donor.objects.get(phone=data.get('phone'))
        
        donor.total_donations += 1
        donor.last_donation_date = date.today()
        if not donor.first_donation_date:
            donor.first_donation_date = date.today()
        donor.save()
        
        DonationRecord.objects.create(
            donor=donor,
            blood_type_donated=donor.blood_type,
            hospital=data.get('hospital', '')
        )
        
        return JsonResponse({
            'status': 'success',
            'message_sw': f'Mchango umerekodiwa! Jumla: {donor.total_donations}'
        })
    except Donor.DoesNotExist:
        return JsonResponse({'error': 'Donor not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# ========== HELPER FUNCTIONS ==========

def find_matching_donors(blood_type_needed, region, district, limit=10):
    """AI-powered donor matching - SAME region and district only"""
    
    compatible_types = {
        'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
        'O+': ['O+', 'A+', 'B+', 'AB+'],
        'A-': ['A-', 'A+', 'AB-', 'AB+'],
        'A+': ['A+', 'AB+'],
        'B-': ['B-', 'B+', 'AB-', 'AB+'],
        'B+': ['B+', 'AB+'],
        'AB-': ['AB-', 'AB+'],
        'AB+': ['AB+'],
    }
    
    compatible = compatible_types.get(blood_type_needed, [blood_type_needed])
    
    # MATCH BY REGION AND DISTRICT ONLY
    donors = Donor.objects.filter(
        blood_type__in=compatible,
        is_eligible=True,
        region=region,
        district=district
    )
    
    return list(donors[:limit])