from django.contrib import admin
from .models import Donor, BloodInventory, EmergencyRequest

@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'phone', 'blood_type', 'region', 'is_eligible')
    list_filter = ('blood_type', 'region', 'is_eligible')
    search_fields = ('full_name', 'phone')

@admin.register(BloodInventory)
class BloodInventoryAdmin(admin.ModelAdmin):
    list_display = ('blood_type', 'quantity_units', 'min_required', 'is_low')
    list_editable = ('quantity_units', 'min_required')
    list_filter = ('blood_type',)

@admin.register(EmergencyRequest)
class EmergencyRequestAdmin(admin.ModelAdmin):
    list_display = ('hospital_name', 'patient_name', 'required_blood_type', 'quantity_needed', 'status', 'created_at')
    list_filter = ('status', 'required_blood_type')
    search_fields = ('hospital_name', 'patient_name')
    list_editable = ('status',)
    readonly_fields = ('created_at',)