from django.contrib import admin
from .models import Hospital, HospitalSpecialization, HospitalFacility, HospitalReview, DiseaseSpecialtyMapping, Appointment


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    """Admin configuration for Hospital model"""
    list_display = ['name', 'city', 'district', 'rating', 'emergency_available', 'is_featured']
    list_filter = ['is_featured', 'emergency_available', 'district', 'city']
    search_fields = ['name', 'city', 'district', 'address']
    readonly_fields = ['created_at', 'updated_at', 'latitude', 'longitude']
    
    fieldsets = (
        ('Hospital Information', {
            'fields': ('name', 'address', 'city', 'district', 'state')
        }),
        ('Contact Details', {
            'fields': ('phone', 'email', 'website')
        }),
        ('Location', {
            'fields': ('latitude', 'longitude'),
            'classes': ('collapse',)
        }),
        ('Facilities', {
            'fields': ('bed_count', 'emergency_available', 'established_year')
        }),
        ('Image & Description', {
            'fields': ('image', 'description')
        }),
        ('Rating & Features', {
            'fields': ('rating', 'is_featured')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class HospitalSpecializationInline(admin.TabularInline):
    """Inline admin for HospitalSpecialization"""
    model = HospitalSpecialization
    extra = 1
    fields = ['specialty_name', 'department_head', 'availability']


class HospitalFacilityInline(admin.TabularInline):
    """Inline admin for HospitalFacility"""
    model = HospitalFacility
    extra = 1
    fields = ['facility_name', 'description']


@admin.register(HospitalSpecialization)
class HospitalSpecializationAdmin(admin.ModelAdmin):
    """Admin configuration for HospitalSpecialization model"""
    list_display = ['specialty_name', 'hospital', 'department_head']
    list_filter = ['specialty_name', 'hospital']
    search_fields = ['specialty_name', 'hospital__name', 'department_head']
    
    fieldsets = (
        ('Hospital & Specialty', {
            'fields': ('hospital', 'specialty_name')
        }),
        ('Department Details', {
            'fields': ('department_head', 'availability')
        }),
    )


@admin.register(HospitalFacility)
class HospitalFacilityAdmin(admin.ModelAdmin):
    """Admin configuration for HospitalFacility model"""
    list_display = ['facility_name', 'hospital']
    list_filter = ['facility_name', 'hospital']
    search_fields = ['facility_name', 'hospital__name']
    
    fieldsets = (
        ('Hospital & Facility', {
            'fields': ('hospital', 'facility_name')
        }),
        ('Description', {
            'fields': ('description',)
        }),
    )


@admin.register(HospitalReview)
class HospitalReviewAdmin(admin.ModelAdmin):
    """Admin configuration for HospitalReview model"""
    list_display = ['reviewer_name', 'hospital', 'rating', 'is_verified', 'created_at']
    list_filter = ['rating', 'is_verified', 'created_at', 'hospital']
    search_fields = ['reviewer_name', 'hospital__name', 'review_text']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Review Information', {
            'fields': ('hospital', 'reviewer_name')
        }),
        ('Rating & Review', {
            'fields': ('rating', 'review_text')
        }),
        ('Status', {
            'fields': ('is_verified',)
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(DiseaseSpecialtyMapping)
class DiseaseSpecialtyMappingAdmin(admin.ModelAdmin):
    """Admin configuration for DiseaseSpecialtyMapping model"""
    list_display = ['disease_name', 'specialty_name', 'priority']
    list_filter = ['specialty_name', 'priority']
    search_fields = ['disease_name', 'specialty_name']
    ordering = ['priority']
    
    fieldsets = (
        ('Disease-Specialty Mapping', {
            'fields': ('disease_name', 'specialty_name', 'priority')
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """Admin configuration for Appointment model"""
    list_display = ['patient_name', 'hospital', 'appointment_date', 'specialty', 'status']
    list_filter = ['status', 'appointment_date', 'specialty', 'hospital']
    search_fields = ['patient_name', 'patient_email', 'patient_phone', 'hospital__name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('patient_name', 'patient_email', 'patient_phone')
        }),
        ('Appointment Details', {
            'fields': ('hospital', 'specialty', 'appointment_date', 'appointment_time')
        }),
        ('Medical Information', {
            'fields': ('reason', 'notes')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing appointment
            return self.readonly_fields + ['patient_name', 'patient_email']
        return self.readonly_fields
