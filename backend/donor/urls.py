from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('index/', views.index_page, name='index_page'),
    path('', views.landing_page, name='landing_page'),
    path('register/', views.register_page, name='register_page'),
    path('donor-dashboard/', views.donor_dashboard, name='donor_dashboard'),
    path('stock/', views.blood_stock_page, name='blood_stock'),
    path('emergency/', views.emergency_page, name='emergency_page'),
    path('chatbot/', views.chatbot_page, name='chatbot'),
    path('api/record-donation/', views.api_record_donation, name='record_donation'),
    # Staff pages
    path('staff-dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('dashboard/', views.hospital_dashboard, name='hospital_dashboard'),
    path('emergency-history/', views.emergency_history, name='emergency_history'),
    path('staff/donors/', views.staff_donor_search, name='staff_donor_search'),
    
    # Auth
    path('login/', views.login_page, name='login_page'),
    path('logout/', views.logout_page, name='logout_page'),
    
    # APIs
    path('api/donors/', views.api_get_donors, name='api_donors'),
    path('api/inventory/', views.api_get_inventory, name='api_inventory'),
    path('api/emergencies/', views.api_get_emergencies, name='api_emergencies'),
    path('api/register/', views.api_register_donor, name='api_register_donor'),
    path('api/emergency/', views.api_emergency_request, name='api_emergency'),
    path('api/user-info/', views.api_user_info, name='api_user_info'),
    path('api/donor/search/', views.api_get_donor_by_phone, name='api_donor_search'),
]