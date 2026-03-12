from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q, Avg
from django.core.paginator import Paginator
import json
import math

from .models import Hospital, HospitalSpecialization, HospitalReview, Appointment


def hospital_list(request):
    """List all hospitals with filters"""
    
    district = request.GET.get('district', '')
    specialty = request.GET.get('specialty', '')
    search = request.GET.get('search', '')
    
    hospitals = Hospital.objects.all()
    
    if district:
        hospitals = hospitals.filter(district__iexact=district)
    
    if specialty:
        hospitals = hospitals.filter(
            specializations__specialty_name__icontains=specialty
        ).distinct()
    
    if search:
        hospitals = hospitals.filter(
            Q(name__icontains=search) |
            Q(address__icontains=search) |
            Q(city__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(hospitals, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Get unique districts and specialties for filters
    districts = Hospital.objects.values_list('district', flat=True).distinct().order_by('district')
    specialties = HospitalSpecialization.objects.values_list(
        'specialty_name', flat=True
    ).distinct().order_by('specialty_name')
    
    context = {
        'page_obj': page_obj,
        'hospitals': page_obj.object_list,
        'districts': districts,
        'specialties': specialties,
        'selected_district': district,
        'selected_specialty': specialty,
        'search_query': search,
    }
    
    return render(request, 'hospital/hospital_list.html', context)


def hospital_detail(request, hospital_id):
    """Hospital detail page"""
    
    hospital = get_object_or_404(Hospital, id=hospital_id)
    specializations = hospital.specializations.all()
    facilities = hospital.facilities.all()
    reviews = hospital.reviews.all()[:10]
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    context = {
        'hospital': hospital,
        'specializations': specializations,
        'facilities': facilities,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'total_reviews': reviews.count(),
    }
    
    return render(request, 'hospital/hospital_detail.html', context)


def hospital_search_by_disease(request, disease_name):
    """Search hospitals by disease specialty"""
    
    from chatbot_app.models import Disease
    
    try:
        disease = Disease.objects.get(name__iexact=disease_name)
        specialty = disease.specialty_required
    except Disease.DoesNotExist:
        specialty = disease_name
    
    # Find hospitals with this specialty
    hospitals = Hospital.objects.filter(
        specializations__specialty_name__icontains=specialty
    ).distinct()
    
    # Filter by user location if provided
    user_location = request.GET.get('location', '')
    if user_location:
        hospitals = hospitals.filter(
            Q(city__icontains=user_location) |
            Q(district__icontains=user_location)
        )
    
    context = {
        'disease_name': disease_name,
        'specialty': specialty,
        'hospitals': hospitals,
        'user_location': user_location,
    }
    
    return render(request, 'hospital/hospital_by_disease.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def book_appointment(request):
    """Book appointment with hospital"""
    
    try:
        data = json.loads(request.body)
        
        hospital_id = data.get('hospital_id')
        patient_name = data.get('patient_name')
        patient_email = data.get('patient_email')
        patient_phone = data.get('patient_phone')
        appointment_date = data.get('appointment_date')
        appointment_time = data.get('appointment_time')
        specialty = data.get('specialty')
        reason = data.get('reason')
        
        # Validation
        if not all([hospital_id, patient_name, patient_email, patient_phone, 
                   appointment_date, appointment_time, specialty, reason]):
            return JsonResponse({
                'error': 'All fields are required'
            }, status=400)
        
        # Create appointment
        hospital = Hospital.objects.get(id=hospital_id)
        appointment = Appointment.objects.create(
            hospital=hospital,
            patient_name=patient_name,
            patient_email=patient_email,
            patient_phone=patient_phone,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            specialty=specialty,
            reason=reason,
            status='confirmed'
        )
        
        return JsonResponse({
            'success': True,
            'appointment_id': appointment.id,
            'message': f'Appointment confirmed! Confirmation details sent to {patient_email}'
        })
    
    except Hospital.DoesNotExist:
        return JsonResponse({'error': 'Hospital not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def submit_review(request):
    """Submit hospital review"""
    
    try:
        data = json.loads(request.body)
        
        hospital_id = data.get('hospital_id')
        reviewer_name = data.get('reviewer_name')
        rating = int(data.get('rating', 5))
        review_text = data.get('review_text')
        
        if rating < 1 or rating > 5:
            return JsonResponse({'error': 'Rating must be between 1 and 5'}, status=400)
        
        hospital = Hospital.objects.get(id=hospital_id)
        
        review = HospitalReview.objects.create(
            hospital=hospital,
            reviewer_name=reviewer_name,
            rating=rating,
            review_text=review_text
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Review submitted successfully!'
        })
    
    except Hospital.DoesNotExist:
        return JsonResponse({'error': 'Hospital not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def get_hospitals_by_location(request):
    """Get hospitals by location (for autocomplete/AJAX)"""
    
    location = request.GET.get('location', '')
    
    if len(location) < 2:
        return JsonResponse({'hospitals': []})
    
    hospitals = Hospital.objects.filter(
        Q(city__icontains=location) |
        Q(district__icontains=location)
    )[:10].values('id', 'name', 'city', 'district')
    
    return JsonResponse({'hospitals': list(hospitals)})


def emergency_hospitals(request):
    """List emergency hospitals"""
    
    location = request.GET.get('location', '')
    
    hospitals = Hospital.objects.filter(emergency_available=True)
    
    if location:
        hospitals = hospitals.filter(
            Q(city__icontains=location) |
            Q(district__icontains=location)
        )
    
    context = {
        'hospitals': hospitals,
        'location': location,
        'title': 'Emergency Hospitals',
    }
    
    return render(request, 'hospital/emergency_hospitals.html', context)


def featured_hospitals(request):
    """List featured hospitals"""
    
    hospitals = Hospital.objects.filter(is_featured=True)
    
    context = {
        'hospitals': hospitals,
        'title': 'Featured Hospitals',
    }
    
    return render(request, 'hospital/featured_hospitals.html', context)


@require_http_methods(["GET"])
def hospital_specialties(request, hospital_id):
    """Get specializations for a hospital"""
    
    hospital = get_object_or_404(Hospital, id=hospital_id)
    specializations = hospital.specializations.all().values('specialty_name', 'department_head', 'availability')
    
    return JsonResponse({
        'hospital_id': hospital_id,
        'hospital_name': hospital.name,
        'specializations': list(specializations)
    })
