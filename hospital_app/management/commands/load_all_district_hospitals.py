from django.core.management.base import BaseCommand
from hospital_app.models import Hospital, HospitalSpecialization, HospitalFacility


class Command(BaseCommand):
    help = 'Load comprehensive hospital data for all 33 Telangana and 26 Andhra Pradesh districts'

    def handle(self, *args, **options):
        self.stdout.write('Loading hospitals for all districts of Telangana and Andhra Pradesh...')
        
        # Don't clear existing - just add new ones
        # Hospital.objects.all().delete()
        
        hospitals_data = self.get_all_district_hospitals()
        
        created_count = 0
        skipped_count = 0
        
        for hospital_data in hospitals_data:
            specializations = hospital_data.pop('specializations', [])
            facilities = hospital_data.pop('facilities', [])
            
            # Generate maps link
            lat = hospital_data.get('latitude')
            lng = hospital_data.get('longitude')
            if lat and lng:
                hospital_data['maps_link'] = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
            
            # Set default image
            hospital_data['image_url'] = f"https://via.placeholder.com/400x300?text={hospital_data['name'].replace(' ', '+')}"
            
            # Check if hospital already exists
            existing = Hospital.objects.filter(
                name=hospital_data['name'],
                city=hospital_data['city']
            ).first()
            
            if existing:
                skipped_count += 1
                continue
            
            hospital = Hospital.objects.create(**hospital_data)
            
            for spec in specializations:
                HospitalSpecialization.objects.create(
                    hospital=hospital,
                    specialty_name=spec
                )
            
            for facility in facilities:
                HospitalFacility.objects.create(
                    hospital=hospital,
                    facility_name=facility
                )
            
            created_count += 1
            self.stdout.write(f'  Created: {hospital.name}, {hospital.city}')
        
        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully loaded {created_count} new hospitals!'))
        self.stdout.write(self.style.WARNING(f'Skipped {skipped_count} existing hospitals.'))

    def get_all_district_hospitals(self):
        """Comprehensive hospital data for all 59 districts"""
        
        # Common specializations
        general_specs = ['General Practice', 'Emergency Medicine', 'Pediatrics', 'Gynecology']
        govt_specs = general_specs + ['Orthopedics', 'ENT', 'Dermatology']
        multi_specs = govt_specs + ['Cardiology', 'Neurology', 'Gastroenterology', 'Pulmonology', 'Nephrology']
        
        # Common facilities
        basic_facilities = ['Emergency Services', 'Pharmacy', 'Laboratory', 'X-Ray']
        govt_facilities = basic_facilities + ['ICU', 'Blood Bank', 'Ambulance']
        advanced_facilities = govt_facilities + ['CT Scan', 'MRI', 'Operation Theaters', 'Dialysis Center']
        
        hospitals = []
        
        # ========================================
        # TELANGANA (33 DISTRICTS)
        # ========================================
        
        # 1. HYDERABAD
        hospitals.extend([
            {
                'name': 'Gandhi Hospital', 'city': 'Hyderabad', 'district': 'Hyderabad', 'state': 'Telangana',
                'address': 'Musheerabad, Hyderabad', 'latitude': 17.4421, 'longitude': 78.4782,
                'phone_number': '040-27853004', 'emergency_available': True, 'bed_count': 1000,
                'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1954
            },
            {
                'name': 'Osmania General Hospital', 'city': 'Hyderabad', 'district': 'Hyderabad', 'state': 'Telangana',
                'address': 'Afzal Gunj, Hyderabad', 'latitude': 17.3753, 'longitude': 78.4815,
                'phone_number': '040-24600146', 'emergency_available': True, 'bed_count': 1800,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1919
            },
        ])
        
        # 2. MEDCHAL-MALKAJGIRI
        hospitals.append({
            'name': 'District Hospital Medchal', 'city': 'Medchal', 'district': 'Medchal-Malkajgiri', 'state': 'Telangana',
            'address': 'Medchal, Hyderabad', 'latitude': 17.6244, 'longitude': 78.4815,
            'phone_number': '08413-222222', 'emergency_available': True, 'bed_count': 250,
            'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 2000
        })
        
        # 3. RANGAREDDY
        hospitals.append({
            'name': 'Government General Hospital Chevella', 'city': 'Chevella', 'district': 'Rangareddy', 'state': 'Telangana',
            'address': 'Chevella, Rangareddy', 'latitude': 17.2833, 'longitude': 77.9833,
            'phone_number': '08415-222333', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1995
        })
        
        # 4. SANGAREDDY
        hospitals.append({
            'name': 'Area Hospital Sangareddy', 'city': 'Sangareddy', 'district': 'Sangareddy', 'state': 'Telangana',
            'address': 'Sangareddy Town', 'latitude': 17.6186, 'longitude': 78.0831,
            'phone_number': '08452-222444', 'emergency_available': True, 'bed_count': 300,
            'rating': 3.9, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 5. MEDAK
        hospitals.append({
            'name': 'Government Hospital Medak', 'city': 'Medak', 'district': 'Medak', 'state': 'Telangana',
            'address': 'Medak Town', 'latitude': 18.0333, 'longitude': 78.2667,
            'phone_number': '08454-222555', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1985
        })
        
        # 6. SIDDIPET
        hospitals.append({
            'name': 'District Hospital Siddipet', 'city': 'Siddipet', 'district': 'Siddipet', 'state': 'Telangana',
            'address': 'Siddipet Town', 'latitude': 18.1043, 'longitude': 78.8523,
            'phone_number': '08457-222666', 'emergency_available': True, 'bed_count': 250,
            'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1995
        })
        
        # 7. JANGAON
        hospitals.append({
            'name': 'Area Hospital Jangaon', 'city': 'Jangaon', 'district': 'Jangaon', 'state': 'Telangana',
            'address': 'Jangaon Town', 'latitude': 17.7226, 'longitude': 79.1514,
            'phone_number': '08716-222777', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1992
        })
        
        # 8. WARANGAL (URBAN)
        hospitals.extend([
            {
                'name': 'MGM Hospital Warangal', 'city': 'Warangal', 'district': 'Warangal Urban', 'state': 'Telangana',
                'address': 'Warangal City', 'latitude': 17.9689, 'longitude': 79.5941,
                'phone_number': '0870-2425252', 'emergency_available': True, 'bed_count': 400,
                'rating': 4.4, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2000
            },
            {
                'name': 'Kakatiya Medical College Hospital', 'city': 'Warangal', 'district': 'Warangal Urban', 'state': 'Telangana',
                'address': 'Warangal', 'latitude': 17.9784, 'longitude': 79.6005,
                'phone_number': '0870-2459191', 'emergency_available': True, 'bed_count': 800,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1958
            },
        ])
        
        # 9. WARANGAL (RURAL)
        hospitals.append({
            'name': 'District Hospital Mahabubabad', 'city': 'Mahabubabad', 'district': 'Warangal Rural', 'state': 'Telangana',
            'address': 'Mahabubabad Town', 'latitude': 17.5978, 'longitude': 80.0031,
            'phone_number': '08718-222888', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1988
        })
        
        # 10. HANAMKONDA
        hospitals.append({
            'name': 'Government General Hospital Hanamkonda', 'city': 'Hanamkonda', 'district': 'Hanamkonda', 'state': 'Telangana',
            'address': 'Hanamkonda', 'latitude': 18.0074, 'longitude': 79.5747,
            'phone_number': '0870-2577777', 'emergency_available': True, 'bed_count': 300,
            'rating': 3.9, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1995
        })
        
        # 11. MAHABUBABAD
        hospitals.append({
            'name': 'Area Hospital Mahabubabad', 'city': 'Mahabubabad', 'district': 'Mahabubabad', 'state': 'Telangana',
            'address': 'Mahabubabad Town', 'latitude': 17.5978, 'longitude': 80.0031,
            'phone_number': '08718-222999', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 12. KHAMMAM
        hospitals.extend([
            {
                'name': 'Government General Hospital Khammam', 'city': 'Khammam', 'district': 'Khammam', 'state': 'Telangana',
                'address': 'Khammam Town', 'latitude': 17.2473, 'longitude': 80.1514,
                'phone_number': '08742-255555', 'emergency_available': True, 'bed_count': 500,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1970
            },
            {
                'name': 'Mamatha Hospital Khammam', 'city': 'Khammam', 'district': 'Khammam', 'state': 'Telangana',
                'address': 'Khammam City', 'latitude': 17.2474, 'longitude': 80.1515,
                'phone_number': '08742-244444', 'emergency_available': True, 'bed_count': 150,
                'rating': 3.8, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 2005
            },
        ])
        
        # 13. BHADRADRI KOTHAGUDEM
        hospitals.append({
            'name': 'Area Hospital Kothagudem', 'city': 'Kothagudem', 'district': 'Bhadradri Kothagudem', 'state': 'Telangana',
            'address': 'Kothagudem', 'latitude': 17.5503, 'longitude': 80.6192,
            'phone_number': '08744-233333', 'emergency_available': True, 'bed_count': 250,
            'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1985
        })
        
        # 14. SURYAPET
        hospitals.append({
            'name': 'District Hospital Suryapet', 'city': 'Suryapet', 'district': 'Suryapet', 'state': 'Telangana',
            'address': 'Suryapet Town', 'latitude': 17.1410, 'longitude': 79.6186,
            'phone_number': '08684-222111', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1992
        })
        
        # 15. NALGONDA
        hospitals.extend([
            {
                'name': 'Government General Hospital Nalgonda', 'city': 'Nalgonda', 'district': 'Nalgonda', 'state': 'Telangana',
                'address': 'Nalgonda Town', 'latitude': 17.0505, 'longitude': 79.2679,
                'phone_number': '08682-244444', 'emergency_available': True, 'bed_count': 400,
                'rating': 3.9, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1975
            },
            {
                'name': 'Care Hospital Nalgonda', 'city': 'Nalgonda', 'district': 'Nalgonda', 'state': 'Telangana',
                'address': 'Nalgonda City', 'latitude': 17.0506, 'longitude': 79.2680,
                'phone_number': '08682-233333', 'emergency_available': True, 'bed_count': 150,
                'rating': 3.7, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 2008
            },
        ])
        
        # 16. YADADRI BHUVANAGIRI
        hospitals.append({
            'name': 'District Hospital Bhongir', 'city': 'Bhongir', 'district': 'Yadadri Bhuvanagiri', 'state': 'Telangana',
            'address': 'Bhongir Town', 'latitude': 17.5104, 'longitude': 78.8851,
            'phone_number': '08685-222222', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 17. KARIMNAGAR
        hospitals.extend([
            {
                'name': 'Government General Hospital Karimnagar', 'city': 'Karimnagar', 'district': 'Karimnagar', 'state': 'Telangana',
                'address': 'Karimnagar Town', 'latitude': 18.4386, 'longitude': 79.1288,
                'phone_number': '0878-2228888', 'emergency_available': True, 'bed_count': 500,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1965
            },
            {
                'name': 'Prathima Institute of Medical Sciences', 'city': 'Karimnagar', 'district': 'Karimnagar', 'state': 'Telangana',
                'address': 'Karimnagar', 'latitude': 18.4387, 'longitude': 79.1289,
                'phone_number': '0878-2220000', 'emergency_available': True, 'bed_count': 600,
                'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2006
            },
        ])
        
        # 18. PEDDAPALLI
        hospitals.append({
            'name': 'Area Hospital Peddapalli', 'city': 'Peddapalli', 'district': 'Peddapalli', 'state': 'Telangana',
            'address': 'Peddapalli Town', 'latitude': 18.6157, 'longitude': 79.3737,
            'phone_number': '08728-222333', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1988
        })
        
        # 19. JAGTIAL
        hospitals.append({
            'name': 'District Hospital Jagtial', 'city': 'Jagtial', 'district': 'Jagtial', 'state': 'Telangana',
            'address': 'Jagtial Town', 'latitude': 18.7937, 'longitude': 78.9176,
            'phone_number': '08722-222444', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1992
        })
        
        # 20. RAJANNA SIRCILLA
        hospitals.append({
            'name': 'Government Hospital Sircilla', 'city': 'Sircilla', 'district': 'Rajanna Sircilla', 'state': 'Telangana',
            'address': 'Sircilla Town', 'latitude': 18.3869, 'longitude': 78.8130,
            'phone_number': '08724-222555', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1985
        })
        
        # 21. NIZAMABAD
        hospitals.extend([
            {
                'name': 'Government General Hospital Nizamabad', 'city': 'Nizamabad', 'district': 'Nizamabad', 'state': 'Telangana',
                'address': 'Nizamabad Town', 'latitude': 18.6725, 'longitude': 78.0941,
                'phone_number': '08462-244444', 'emergency_available': True, 'bed_count': 450,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1972
            },
            {
                'name': 'Care Hospital Nizamabad', 'city': 'Nizamabad', 'district': 'Nizamabad', 'state': 'Telangana',
                'address': 'Nizamabad City', 'latitude': 18.6726, 'longitude': 78.0942,
                'phone_number': '08462-233333', 'emergency_available': True, 'bed_count': 200,
                'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 2010
            },
        ])
        
        # 22. KAMAREDDY
        hospitals.append({
            'name': 'District Hospital Kamareddy', 'city': 'Kamareddy', 'district': 'Kamareddy', 'state': 'Telangana',
            'address': 'Kamareddy Town', 'latitude': 18.3220, 'longitude': 78.3381,
            'phone_number': '08464-222666', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 23. NIRMAL
        hospitals.append({
            'name': 'Government Hospital Nirmal', 'city': 'Nirmal', 'district': 'Nirmal', 'state': 'Telangana',
            'address': 'Nirmal Town', 'latitude': 19.0969, 'longitude': 78.3428,
            'phone_number': '08734-222777', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1988
        })
        
        # 24. ADILABAD
        hospitals.extend([
            {
                'name': 'Government General Hospital Adilabad', 'city': 'Adilabad', 'district': 'Adilabad', 'state': 'Telangana',
                'address': 'Adilabad Town', 'latitude': 19.6642, 'longitude': 78.5318,
                'phone_number': '08732-244444', 'emergency_available': True, 'bed_count': 350,
                'rating': 3.9, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1970
            },
            {
                'name': 'Rajiv Gandhi Institute Medical Sciences', 'city': 'Adilabad', 'district': 'Adilabad', 'state': 'Telangana',
                'address': 'Adilabad', 'latitude': 19.6643, 'longitude': 78.5319,
                'phone_number': '08732-233333', 'emergency_available': True, 'bed_count': 500,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2006
            },
        ])
        
        # 25. MANCHERIAL
        hospitals.append({
            'name': 'District Hospital Mancherial', 'city': 'Mancherial', 'district': 'Mancherial', 'state': 'Telangana',
            'address': 'Mancherial Town', 'latitude': 18.8730, 'longitude': 79.4628,
            'phone_number': '08736-222888', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1992
        })
        
        # 26. KUMURAM BHEEM ASIFABAD
        hospitals.append({
            'name': 'Government Hospital Asifabad', 'city': 'Asifabad', 'district': 'Kumuram Bheem Asifabad', 'state': 'Telangana',
            'address': 'Asifabad Town', 'latitude': 19.3591, 'longitude': 79.2847,
            'phone_number': '08739-222999', 'emergency_available': True, 'bed_count': 120,
            'rating': 3.4, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1985
        })
        
        # 27. BHADRADRI (Additional coverage)
        hospitals.append({
            'name': 'CHC Bhadrachalam', 'city': 'Bhadrachalam', 'district': 'Bhadradri Kothagudem', 'state': 'Telangana',
            'address': 'Bhadrachalam', 'latitude': 17.6688, 'longitude': 80.8936,
            'phone_number': '08749-222111', 'emergency_available': True, 'bed_count': 100,
            'rating': 3.3, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1990
        })
        
        # 28. JAYASHANKAR BHUPALPALLY
        hospitals.append({
            'name': 'District Hospital Bhupalpally', 'city': 'Bhupalpally', 'district': 'Jayashankar Bhupalpally', 'state': 'Telangana',
            'address': 'Bhupalpally Town', 'latitude': 18.3970, 'longitude': 79.9806,
            'phone_number': '08719-222222', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1988
        })
        
        # 29. MULUGU
        hospitals.append({
            'name': 'Government Hospital Mulugu', 'city': 'Mulugu', 'district': 'Mulugu', 'state': 'Telangana',
            'address': 'Mulugu Town', 'latitude': 18.1895, 'longitude': 79.9482,
            'phone_number': '08717-222333', 'emergency_available': True, 'bed_count': 80,
            'rating': 3.2, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1992
        })
        
        # 30. NAGARKURNOOL
        hospitals.append({
            'name': 'District Hospital Nagarkurnool', 'city': 'Nagarkurnool', 'district': 'Nagarkurnool', 'state': 'Telangana',
            'address': 'Nagarkurnool Town', 'latitude': 16.4893, 'longitude': 78.3186,
            'phone_number': '08542-222444', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 31. WANAPARTHY
        hospitals.append({
            'name': 'Government Hospital Wanaparthy', 'city': 'Wanaparthy', 'district': 'Wanaparthy', 'state': 'Telangana',
            'address': 'Wanaparthy Town', 'latitude': 16.3667, 'longitude': 78.0667,
            'phone_number': '08546-222555', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1988
        })
        
        # 32. NARAYANPET
        hospitals.append({
            'name': 'District Hospital Narayanpet', 'city': 'Narayanpet', 'district': 'Narayanpet', 'state': 'Telangana',
            'address': 'Narayanpet Town', 'latitude': 16.7450, 'longitude': 77.4939,
            'phone_number': '08551-222666', 'emergency_available': True, 'bed_count': 120,
            'rating': 3.4, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1992
        })
        
        # 33. JOGULAMBA GADWAL
        hospitals.append({
            'name': 'Government Hospital Gadwal', 'city': 'Gadwal', 'district': 'Jogulamba Gadwal', 'state': 'Telangana',
            'address': 'Gadwal Town', 'latitude': 16.2333, 'longitude': 77.8,
            'phone_number': '08509-222777', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1990
        })
        
        # ========================================
        # ANDHRA PRADESH (26 DISTRICTS)
        # ========================================
        
        # 1. VISAKHAPATNAM
        hospitals.extend([
            {
                'name': 'King George Hospital', 'city': 'Visakhapatnam', 'district': 'Visakhapatnam', 'state': 'Andhra Pradesh',
                'address': 'Maharani Peta, Visakhapatnam', 'latitude': 17.7231, 'longitude': 83.3012,
                'phone_number': '0891-2564466', 'emergency_available': True, 'bed_count': 1200,
                'rating': 4.3, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1923
            },
            {
                'name': 'Seven Hills Hospital', 'city': 'Visakhapatnam', 'district': 'Visakhapatnam', 'state': 'Andhra Pradesh',
                'address': 'Rockdale Layout, Visakhapatnam', 'latitude': 17.7500, 'longitude': 83.3167,
                'phone_number': '0891-2790999', 'emergency_available': True, 'bed_count': 300,
                'rating': 4.5, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2000
            },
        ])
        
        # 2. VIZIANAGARAM
        hospitals.append({
            'name': 'Government General Hospital Vizianagaram', 'city': 'Vizianagaram', 'district': 'Vizianagaram', 'state': 'Andhra Pradesh',
            'address': 'Vizianagaram Town', 'latitude': 18.1167, 'longitude': 83.4000,
            'phone_number': '08922-222888', 'emergency_available': True, 'bed_count': 400,
            'rating': 3.9, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1975
        })
        
        # 3. PARVATHIPURAM MANYAM
        hospitals.append({
            'name': 'Area Hospital Parvathipuram', 'city': 'Parvathipuram', 'district': 'Parvathipuram Manyam', 'state': 'Andhra Pradesh',
            'address': 'Parvathipuram Town', 'latitude': 18.7833, 'longitude': 83.4167,
            'phone_number': '08941-222999', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1988
        })
        
        # 4. ALLURI SITHARAMA RAJU
        hospitals.append({
            'name': 'Government Hospital Paderu', 'city': 'Paderu', 'district': 'Alluri Sitharama Raju', 'state': 'Andhra Pradesh',
            'address': 'Paderu', 'latitude': 17.7333, 'longitude': 82.6500,
            'phone_number': '08936-222111', 'emergency_available': True, 'bed_count': 100,
            'rating': 3.3, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1990
        })
        
        # 5. ANAKAPALLI
        hospitals.append({
            'name': 'District Hospital Anakapalli', 'city': 'Anakapalli', 'district': 'Anakapalli', 'state': 'Andhra Pradesh',
            'address': 'Anakapalli Town', 'latitude': 17.6914, 'longitude': 82.9989,
            'phone_number': '08924-222222', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1985
        })
        
        # 6. KAKINADA (EAST GODAVARI)
        hospitals.extend([
            {
                'name': 'Government General Hospital Kakinada', 'city': 'Kakinada', 'district': 'Kakinada', 'state': 'Andhra Pradesh',
                'address': 'Kakinada Town', 'latitude': 16.9891, 'longitude': 82.2475,
                'phone_number': '0884-2365555', 'emergency_available': True, 'bed_count': 600,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1965
            },
            {
                'name': 'Apollo Hospitals Kakinada', 'city': 'Kakinada', 'district': 'Kakinada', 'state': 'Andhra Pradesh',
                'address': 'Kakinada City', 'latitude': 16.9892, 'longitude': 82.2476,
                'phone_number': '0884-2377777', 'emergency_available': True, 'bed_count': 200,
                'rating': 4.3, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2008
            },
        ])
        
        # 7. EAST GODAVARI
        hospitals.append({
            'name': 'Government General Hospital Rajahmundry', 'city': 'Rajahmundry', 'district': 'East Godavari', 'state': 'Andhra Pradesh',
            'address': 'Rajahmundry', 'latitude': 17.0005, 'longitude': 81.8040,
            'phone_number': '0883-2426666', 'emergency_available': True, 'bed_count': 700,
            'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1960
        })
        
        # 8. KONASEEMA
        hospitals.append({
            'name': 'Area Hospital Amalapuram', 'city': 'Amalapuram', 'district': 'Konaseema', 'state': 'Andhra Pradesh',
            'address': 'Amalapuram Town', 'latitude': 16.5833, 'longitude': 82.0167,
            'phone_number': '08856-222333', 'emergency_available': True, 'bed_count': 180,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1988
        })
        
        # 9. WEST GODAVARI
        hospitals.append({
            'name': 'Government Hospital Eluru', 'city': 'Eluru', 'district': 'West Godavari', 'state': 'Andhra Pradesh',
            'address': 'Eluru Town', 'latitude': 16.7107, 'longitude': 81.0953,
            'phone_number': '08812-255555', 'emergency_available': True, 'bed_count': 450,
            'rating': 4.0, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1970
        })
        
        # 10. ELURU
        hospitals.append({
            'name': 'District Hospital Eluru', 'city': 'Eluru', 'district': 'Eluru', 'state': 'Andhra Pradesh',
            'address': 'Eluru City', 'latitude': 16.7108, 'longitude': 81.0954,
            'phone_number': '08812-244444', 'emergency_available': True, 'bed_count': 300,
            'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1992
        })
        
        # 11. KRISHNA (VIJAYAWADA)
        hospitals.extend([
            {
                'name': 'Government General Hospital Vijayawada', 'city': 'Vijayawada', 'district': 'Krishna', 'state': 'Andhra Pradesh',
                'address': 'Vijayawada', 'latitude': 16.5062, 'longitude': 80.6480,
                'phone_number': '0866-2578888', 'emergency_available': True, 'bed_count': 1000,
                'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1955
            },
            {
                'name': 'Ramesh Hospitals Vijayawada', 'city': 'Vijayawada', 'district': 'Krishna', 'state': 'Andhra Pradesh',
                'address': 'Vijayawada City', 'latitude': 16.5063, 'longitude': 80.6481,
                'phone_number': '0866-6617777', 'emergency_available': True, 'bed_count': 400,
                'rating': 4.5, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1999
            },
        ])
        
        # 12. NTR DISTRICT
        hospitals.append({
            'name': 'District Hospital Machilipatnam', 'city': 'Machilipatnam', 'district': 'NTR District', 'state': 'Andhra Pradesh',
            'address': 'Machilipatnam', 'latitude': 16.1875, 'longitude': 81.1389,
            'phone_number': '08672-222444', 'emergency_available': True, 'bed_count': 250,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1985
        })
        
        # 13. GUNTUR
        hospitals.extend([
            {
                'name': 'Government General Hospital Guntur', 'city': 'Guntur', 'district': 'Guntur', 'state': 'Andhra Pradesh',
                'address': 'Guntur', 'latitude': 16.3067, 'longitude': 80.4365,
                'phone_number': '0863-2337777', 'emergency_available': True, 'bed_count': 800,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1958
            },
            {
                'name': 'NRI General Hospital Guntur', 'city': 'Guntur', 'district': 'Guntur', 'state': 'Andhra Pradesh',
                'address': 'Guntur City', 'latitude': 16.3068, 'longitude': 80.4366,
                'phone_number': '0863-2346666', 'emergency_available': True, 'bed_count': 300,
                'rating': 4.3, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2005
            },
        ])
        
        # 14. PALNADU
        hospitals.append({
            'name': 'District Hospital Narasaraopet', 'city': 'Narasaraopet', 'district': 'Palnadu', 'state': 'Andhra Pradesh',
            'address': 'Narasaraopet', 'latitude': 16.2333, 'longitude': 80.05,
            'phone_number': '08647-222555', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1988
        })
        
        # 15. BAPATLA
        hospitals.append({
            'name': 'Government Hospital Bapatla', 'city': 'Bapatla', 'district': 'Bapatla', 'state': 'Andhra Pradesh',
            'address': 'Bapatla Town', 'latitude': 15.9044, 'longitude': 80.4675,
            'phone_number': '08643-222666', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.5, 'specializations': general_specs, 'facilities': basic_facilities, 'established_year': 1990
        })
        
        # 16. PRAKASAM (ONGOLE)
        hospitals.extend([
            {
                'name': 'Government General Hospital Ongole', 'city': 'Ongole', 'district': 'Prakasam', 'state': 'Andhra Pradesh',
                'address': 'Ongole', 'latitude': 15.5057, 'longitude': 80.0499,
                'phone_number': '08592-233333', 'emergency_available': True, 'bed_count': 500,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1968
            },
            {
                'name': 'Care Hospital Ongole', 'city': 'Ongole', 'district': 'Prakasam', 'state': 'Andhra Pradesh',
                'address': 'Ongole City', 'latitude': 15.5058, 'longitude': 80.0500,
                'phone_number': '08592-244444', 'emergency_available': True, 'bed_count': 200,
                'rating': 3.9, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 2010
            },
        ])
        
        # 17. NELLORE (SPSR)
        hospitals.extend([
            {
                'name': 'Government General Hospital Nellore', 'city': 'Nellore', 'district': 'Nellore', 'state': 'Andhra Pradesh',
                'address': 'Nellore', 'latitude': 14.4426, 'longitude': 79.9865,
                'phone_number': '0861-2322222', 'emergency_available': True, 'bed_count': 700,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1962
            },
            {
                'name': 'Narayana Medical College Hospital', 'city': 'Nellore', 'district': 'Nellore', 'state': 'Andhra Pradesh',
                'address': 'Nellore City', 'latitude': 14.4427, 'longitude': 79.9866,
                'phone_number': '0861-2317777', 'emergency_available': True, 'bed_count': 1000,
                'rating': 4.4, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1987
            },
        ])
        
        # 18. TIRUPATI
        hospitals.extend([
            {
                'name': 'SVIMS Hospital Tirupati', 'city': 'Tirupati', 'district': 'Tirupati', 'state': 'Andhra Pradesh',
                'address': 'Tirupati', 'latitude': 13.6288, 'longitude': 79.4192,
                'phone_number': '0877-2287777', 'emergency_available': True, 'bed_count': 1500,
                'rating': 4.6, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1993
            },
            {
                'name': 'Government General Hospital Tirupati', 'city': 'Tirupati', 'district': 'Tirupati', 'state': 'Andhra Pradesh',
                'address': 'Tirupati City', 'latitude': 13.6289, 'longitude': 79.4193,
                'phone_number': '0877-2248888', 'emergency_available': True, 'bed_count': 400,
                'rating': 3.9, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1970
            },
        ])
        
        # 19. CHITTOOR
        hospitals.append({
            'name': 'Government General Hospital Chittoor', 'city': 'Chittoor', 'district': 'Chittoor', 'state': 'Andhra Pradesh',
            'address': 'Chittoor', 'latitude': 13.2172, 'longitude': 79.1003,
            'phone_number': '08572-244444', 'emergency_available': True, 'bed_count': 450,
            'rating': 3.9, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1972
        })
        
        # 20. ANNAMAYYA
        hospitals.append({
            'name': 'District Hospital Madanapalle', 'city': 'Madanapalle', 'district': 'Annamayya', 'state': 'Andhra Pradesh',
            'address': 'Madanapalle', 'latitude': 13.5503, 'longitude': 78.5026,
            'phone_number': '08571-222555', 'emergency_available': True, 'bed_count': 200,
            'rating': 3.7, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1988
        })
        
        # 21. YSR KADAPA
        hospitals.extend([
            {
                'name': 'Government General Hospital Kadapa', 'city': 'Kadapa', 'district': 'YSR Kadapa', 'state': 'Andhra Pradesh',
                'address': 'Kadapa', 'latitude': 14.4674, 'longitude': 78.8241,
                'phone_number': '08562-244444', 'emergency_available': True, 'bed_count': 600,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1965
            },
            {
                'name': 'Rajiv Gandhi Institute Medical Sciences Kadapa', 'city': 'Kadapa', 'district': 'YSR Kadapa', 'state': 'Andhra Pradesh',
                'address': 'Kadapa City', 'latitude': 14.4675, 'longitude': 78.8242,
                'phone_number': '08562-233333', 'emergency_available': True, 'bed_count': 800,
                'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 2008
            },
        ])
        
        # 22. ANANTAPUR
        hospitals.extend([
            {
                'name': 'Government General Hospital Anantapur', 'city': 'Anantapur', 'district': 'Anantapur', 'state': 'Andhra Pradesh',
                'address': 'Anantapur', 'latitude': 14.6819, 'longitude': 77.6006,
                'phone_number': '08554-255555', 'emergency_available': True, 'bed_count': 650,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1960
            },
            {
                'name': 'Rural Development Trust Hospital', 'city': 'Anantapur', 'district': 'Anantapur', 'state': 'Andhra Pradesh',
                'address': 'Bathalapalli, Anantapur', 'latitude': 14.4667, 'longitude': 77.7667,
                'phone_number': '08558-269999', 'emergency_available': True, 'bed_count': 300,
                'rating': 4.4, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1980
            },
        ])
        
        # 23. SRI SATHYA SAI
        hospitals.append({
            'name': 'District Hospital Puttaparthi', 'city': 'Puttaparthi', 'district': 'Sri Sathya Sai', 'state': 'Andhra Pradesh',
            'address': 'Puttaparthi', 'latitude': 14.1667, 'longitude': 77.8167,
            'phone_number': '08555-222666', 'emergency_available': True, 'bed_count': 150,
            'rating': 3.6, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1990
        })
        
        # 24. KURNOOL
        hospitals.extend([
            {
                'name': 'Government General Hospital Kurnool', 'city': 'Kurnool', 'district': 'Kurnool', 'state': 'Andhra Pradesh',
                'address': 'Kurnool', 'latitude': 15.8281, 'longitude': 78.0373,
                'phone_number': '08518-244444', 'emergency_available': True, 'bed_count': 700,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1958
            },
            {
                'name': 'Kurnool Medical College Hospital', 'city': 'Kurnool', 'district': 'Kurnool', 'state': 'Andhra Pradesh',
                'address': 'Kurnool City', 'latitude': 15.8282, 'longitude': 78.0374,
                'phone_number': '08518-233333', 'emergency_available': True, 'bed_count': 900,
                'rating': 4.2, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1956
            },
        ])
        
        # 25. NANDYAL
        hospitals.append({
            'name': 'District Hospital Nandyal', 'city': 'Nandyal', 'district': 'Nandyal', 'state': 'Andhra Pradesh',
            'address': 'Nandyal', 'latitude': 15.4770, 'longitude': 78.4839,
            'phone_number': '08514-222777', 'emergency_available': True, 'bed_count': 300,
            'rating': 3.8, 'specializations': govt_specs, 'facilities': govt_facilities, 'established_year': 1985
        })
        
        # 26. SRIKAKULAM
        hospitals.extend([
            {
                'name': 'Government General Hospital Srikakulam', 'city': 'Srikakulam', 'district': 'Srikakulam', 'state': 'Andhra Pradesh',
                'address': 'Srikakulam', 'latitude': 18.2949, 'longitude': 83.8938,
                'phone_number': '08942-244444', 'emergency_available': True, 'bed_count': 500,
                'rating': 4.0, 'specializations': multi_specs, 'facilities': govt_facilities, 'established_year': 1968
            },
            {
                'name': 'Rangaraya Medical College Hospital', 'city': 'Srikakulam', 'district': 'Srikakulam', 'state': 'Andhra Pradesh',
                'address': 'Srikakulam City', 'latitude': 18.2950, 'longitude': 83.8939,
                'phone_number': '08942-233333', 'emergency_available': True, 'bed_count': 600,
                'rating': 4.1, 'specializations': multi_specs, 'facilities': advanced_facilities, 'established_year': 1958
            },
        ])
        
        return hospitals
