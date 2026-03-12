from django.db import models


class Hospital(models.Model):
    """Hospital information"""
    HOSPITAL_TYPES = [
        ('super_specialty', 'Super Specialty Hospital'),
        ('multi_specialty', 'Multi Specialty Hospital'),
        ('general', 'General Hospital'),
        ('govt_general', 'Government General Hospital'),
        ('district', 'District Hospital'),
        ('area', 'Area Hospital'),
        ('community', 'Community Health Center'),
        ('phc', 'Primary Health Center (PHC)'),
        ('uphc', 'Urban Primary Health Center'),
        ('clinic', 'Clinic/Nursing Home'),
        ('eye', 'Eye Hospital'),
        ('maternity', 'Maternity Hospital'),
        ('children', 'Children Hospital'),
        ('teaching', 'Teaching Hospital'),
    ]
    
    name = models.CharField(max_length=255)
    hospital_type = models.CharField(max_length=50, choices=HOSPITAL_TYPES, default='general')
    address = models.TextField()
    district = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    mandal = models.CharField(max_length=100, blank=True, default='')
    village = models.CharField(max_length=100, blank=True, default='')
    pincode = models.CharField(max_length=10, blank=True, default='')
    state = models.CharField(max_length=100, default='Andhra Pradesh')
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    emergency_available = models.BooleanField(default=True)
    bed_count = models.IntegerField(null=True, blank=True)
    rating = models.FloatField(default=4.0, help_text="Rating out of 5")
    image = models.ImageField(upload_to='hospital_images/', null=True, blank=True)
    image_url = models.URLField(blank=True, help_text="URL to hospital image")
    maps_link = models.URLField(blank=True, help_text="Google Maps link")
    description = models.TextField(blank=True)
    established_year = models.IntegerField(null=True, blank=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['district']),
            models.Index(fields=['city']),
            models.Index(fields=['state']),
            models.Index(fields=['mandal']),
            models.Index(fields=['hospital_type']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_type_display_short(self):
        type_short = {
            'super_specialty': 'Super Specialty',
            'multi_specialty': 'Multi Specialty',
            'general': 'General',
            'govt_general': 'Govt. General',
            'district': 'District Hospital',
            'area': 'Area Hospital',
            'community': 'CHC',
            'phc': 'PHC',
            'uphc': 'Urban PHC',
            'clinic': 'Clinic',
            'eye': 'Eye Hospital',
            'maternity': 'Maternity',
            'children': 'Children',
            'teaching': 'Teaching',
        }
        return type_short.get(self.hospital_type, self.hospital_type)


class HospitalSpecialization(models.Model):
    """Specializations offered by hospitals"""
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='specializations')
    specialty_name = models.CharField(max_length=100)
    department_head = models.CharField(max_length=200, blank=True)
    availability = models.CharField(max_length=100, default='24x7')
    
    class Meta:
        unique_together = ('hospital', 'specialty_name')
    
    def __str__(self):
        return f"{self.hospital.name} - {self.specialty_name}"


class HospitalFacility(models.Model):
    """Facilities available at hospital"""
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='facilities')
    facility_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ('hospital', 'facility_name')
    
    def __str__(self):
        return f"{self.hospital.name} - {self.facility_name}"


class HospitalReview(models.Model):
    """Patient reviews for hospitals"""
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='reviews')
    reviewer_name = models.CharField(max_length=150)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    review_text = models.TextField()
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.hospital.name} - {self.rating}⭐"


class DiseaseSpecialtyMapping(models.Model):
    """Map diseases to required specialties"""
    disease_name = models.CharField(max_length=200)
    specialty_name = models.CharField(max_length=100)
    priority = models.IntegerField(default=1)
    
    class Meta:
        unique_together = ('disease_name', 'specialty_name')
    
    def __str__(self):
        return f"{self.disease_name} -> {self.specialty_name}"


class Appointment(models.Model):
    """Hospital appointments/bookings"""
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='appointments')
    patient_name = models.CharField(max_length=200)
    patient_email = models.EmailField()
    patient_phone = models.CharField(max_length=15)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    specialty = models.CharField(max_length=100)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-appointment_date']
    
    def __str__(self):
        return f"{self.patient_name} - {self.hospital.name}"
