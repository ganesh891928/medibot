from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import json
import uuid
import re
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2

from .models import ChatSession, ChatMessage, Symptom, Disease, PredictionHistory, Feedback, DiseaseSymptom
from hospital_app.models import Hospital, HospitalSpecialization, DiseaseSpecialtyMapping


class ChatbotEngine:
    """AI Chatbot Engine with built-in NLP and disease prediction"""
    
    @staticmethod
    def suggest_related_symptoms(current_symptoms):
        """Suggest related symptoms based on current symptoms"""
        if not current_symptoms:
            return []
        
        # Get diseases that match current symptoms
        related_diseases = set()
        for symptom in current_symptoms:
            disease_symptoms = DiseaseSymptom.objects.filter(symptom=symptom).select_related('disease')
            for ds in disease_symptoms:
                related_diseases.add(ds.disease)
        
        # Get all symptoms from those diseases
        suggested_symptoms = set()
        for disease in related_diseases:
            disease_symptoms = DiseaseSymptom.objects.filter(disease=disease).select_related('symptom')
            for ds in disease_symptoms:
                if ds.symptom not in current_symptoms:
                    suggested_symptoms.add(ds.symptom)
        
        # Return top 6 most relevant symptoms
        return list(suggested_symptoms)[:6]
    
    @staticmethod
    def analyze_user_intent(text):
        """Analyze what the user is trying to communicate"""
        text_lower = text.lower()
        
        intent = {
            'has_symptoms': False,
            'has_location': False,
            'has_duration': False,
            'has_severity': False,
            'asking_question': False,
            'greeting': False,
            'direct_hospital_query': False,
            'duration_text': None,
            'severity_level': None
        }
        
        # Check for direct hospital queries (without symptoms)
        hospital_keywords = ['hospital', 'hospitals', 'clinic', 'clinics', 'medical center', 'doctor', 'doctors', 'healthcare']
        location_indicators = ['in', 'at', 'near', 'around', 'best in', 'good in', 'suggest', 'recommend', 'show', 'find', 'list']
        
        has_hospital_keyword = any(keyword in text_lower for keyword in hospital_keywords)
        has_location_indicator = any(indicator in text_lower for indicator in location_indicators)
        
        # Also check if ONLY asking for hospitals (no symptom words)
        symptom_indicators = ['pain', 'ache', 'fever', 'feel', 'feeling', 'sick', 'hurt', 'suffering', 'problem', 'issue', 'symptom']
        has_symptom_words = any(symptom in text_lower for symptom in symptom_indicators)
        
        # Direct hospital query if: (hospital keyword + location indicator) OR (just hospital keyword without symptom words)
        if (has_hospital_keyword and has_location_indicator) or (has_hospital_keyword and not has_symptom_words and len(text_lower.split()) <= 10):
            intent['direct_hospital_query'] = True
        
        # Check for greetings
        greetings = ['hi', 'hello', 'hey', 'good morning', 'good evening', 'good afternoon']
        if any(g in text_lower for g in greetings):
            intent['greeting'] = True
        
        # Check for questions
        question_words = ['what', 'how', 'why', 'when', 'where', 'which', 'can you', 'could you', 'should i']
        if any(q in text_lower for q in question_words) or '?' in text:
            intent['asking_question'] = True
        
        # Check for duration indicators
        duration_patterns = [
            r'(since|from|for|past) (yesterday|today|last \w+|\d+ days?|\d+ weeks?|\d+ months?)',
            r'(started|began) (yesterday|today|last \w+|\d+ days? ago)',
        ]
        import re
        for pattern in duration_patterns:
            match = re.search(pattern, text_lower)
            if match:
                intent['has_duration'] = True
                intent['duration_text'] = match.group(0)
                break
        
        # Check for severity indicators
        severity_keywords = {
            'severe': ['severe', 'intense', 'extreme', 'unbearable', 'terrible', 'worst'],
            'moderate': ['moderate', 'uncomfortable', 'bothering', 'troubling'],
            'mild': ['mild', 'slight', 'little', 'bit of']
        }
        for level, keywords in severity_keywords.items():
            if any(k in text_lower for k in keywords):
                intent['has_severity'] = True
                intent['severity_level'] = level
                break
        
        return intent
    
    @staticmethod
    def generate_contextual_response(session, user_message, extracted_symptoms, intent):
        """Generate intelligent contextual response based on conversation"""
        all_symptoms = list(session.symptoms.all())
        
        # Check if user is saying they have no more symptoms
        no_more_phrases = ['no more', 'only these', 'thats all', "that's all", 'nothing else', 
                          'just these', 'these only', 'only previous', 'previous symptoms only']
        if any(phrase in user_message.lower() for phrase in no_more_phrases):
            if len(all_symptoms) >= 2:
                return ("Understood. Let me analyze your symptoms now...", "analyzing")
            else:
                # Show symptom suggestions when user has < 2 symptoms
                suggested = ChatbotEngine.suggest_related_symptoms(all_symptoms)
                
                if suggested:
                    response = "I understand, but I need at least 2 symptoms for an accurate assessment.\n\n"
                    response += "**Are you experiencing any of these related symptoms?**\n"
                    for symptom in suggested:
                        response += f"• {symptom.name}\n"
                    response += "\nPlease select from above or describe any other symptoms you have."
                    return (response, "symptom_suggestion")
                else:
                    return ("I need at least one more symptom to provide an accurate assessment. Please describe any other discomfort you're experiencing.", "clarification")
        
        # If user is asking a question
        if intent['asking_question'] and not extracted_symptoms:
            return ("I'm here to help you understand your symptoms and find nearby hospitals. "
                   "Please describe what you're experiencing, and I'll do my best to assist you. "
                   "For example, you can tell me about any pain, discomfort, or health concerns you have."), "clarification"
        
        # If user is greeting
        if intent['greeting'] and not extracted_symptoms:
            return ("Hello! I'm MediBot, your AI health assistant. 👋\n\n"
                   "I'm here to help you understand your symptoms and find appropriate medical care. "
                   "Please tell me what symptoms you're experiencing, and I'll provide guidance."), "text"
        
        # If new symptoms found
        if extracted_symptoms:
            new_symptoms = [s for s in extracted_symptoms if s not in all_symptoms]
            
            if new_symptoms:
                response = f"I understand you're experiencing **{', '.join([s.name for s in new_symptoms])}**"
                
                # Add context about duration if provided
                if intent['has_duration']:
                    response += f" {intent['duration_text']}"
                
                # Add context about severity if provided
                if intent['has_severity']:
                    response += f". You mentioned it's {intent['severity_level']}"
                
                response += ".\n\n"
                
                # Always ask for more symptoms if less than 2
                if len(all_symptoms) < 2:
                    # Get suggested symptoms
                    suggested = ChatbotEngine.suggest_related_symptoms(all_symptoms)
                    
                    response += "To provide an accurate assessment, I need more information about your symptoms.\n\n"
                    
                    if suggested:
                        response += "**Are you also experiencing any of these?**\n"
                        for symptom in suggested:
                            response += f"• {symptom.name}\n"
                        response += "\nYou can select from above or describe any other symptoms. "
                        response += "Type 'only these symptoms' if you don't have any other symptoms."
                    else:
                        response += "Please tell me about any other symptoms you're experiencing, or type 'only these symptoms' if you don't have any other symptoms."
                    
                    return response, "symptom_suggestion"
                else:
                    # Have enough symptoms, but still offer to add more
                    suggested = ChatbotEngine.suggest_related_symptoms(all_symptoms)
                    
                    if suggested:
                        response += "**Do you have any of these additional symptoms?**\n"
                        for symptom in suggested:
                            response += f"• {symptom.name}\n"
                        response += "\nSelect from above, describe other symptoms, or type 'analyze now' to proceed with current symptoms."
                    else:
                        response += "Do you have any other symptoms? Type 'analyze now' to proceed with assessment."
                    
                    return response, "symptom_suggestion"
            else:
                # Same symptom repeated - still show suggestions if we need more symptoms
                if len(all_symptoms) < 2:
                    suggested = ChatbotEngine.suggest_related_symptoms(all_symptoms)
                    
                    response = "I've already noted that symptom. "
                    response += "To provide an accurate assessment, I need at least one more symptom.\n\n"
                    
                    if suggested:
                        response += "**Are you experiencing any of these?**\n"
                        for symptom in suggested:
                            response += f"• {symptom.name}\n"
                        response += "\nSelect from above or describe any other symptoms."
                        return response, "symptom_suggestion"
                    else:
                        response += "Please describe any other symptoms you're experiencing."
                        return response, "clarification"
                else:
                    # Have enough symptoms
                    suggested = ChatbotEngine.suggest_related_symptoms(all_symptoms)
                    
                    response = "I've already noted that symptom. "
                    
                    if suggested:
                        response += "**Do you have any of these additional symptoms?**\n"
                        for symptom in suggested:
                            response += f"• {symptom.name}\n"
                        response += "\nSelect from above, or type 'analyze now' to proceed with assessment."
                        return response, "symptom_suggestion"
                    else:
                        response += "Type 'analyze now' to proceed with assessment, or describe any other symptoms."
                        return response, "clarification"
        
        # No symptoms found but user provided text
        if len(user_message.split()) > 3:
            # User wrote something but no symptoms detected
            return ("I understand you're not feeling well, but I couldn't identify specific symptoms from what you shared. "
                   "Could you describe your symptoms more specifically? For example:\n"
                   "• 'I have a headache and fever'\n"
                   "• 'My stomach hurts and I feel nauseous'\n"
                   "• 'I have chest pain when I breathe'"), "clarification"
        else:
            return ("Please describe your symptoms in detail. The more information you provide, "
                   "the better I can help you."), "clarification"
        """Calculate distance between two coordinates in kilometers using Haversine formula"""
        R = 6371  # Earth's radius in kilometers
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        distance = R * c
        
        return round(distance, 2)
    
    @staticmethod
    def extract_location_from_text(text):
        """Extract location information from user text - supports all Telangana and Andhra Pradesh districts"""
        text_lower = text.lower()
        
        # Common typos/variations for major cities
        location_corrections = {
            'hyderbad': 'Hyderabad',
            'hydrabad': 'Hyderabad',
            'hyd': 'Hyderabad',
            'vizag': 'Visakhapatnam',
            'visakapatnam': 'Visakhapatnam',
            'vishakhapatnam': 'Visakhapatnam',
            'vijayawada': 'Vijayawada',
            'vijayavada': 'Vijayawada',
            'warangal': 'Warangal',
            'warangel': 'Warangal',
            'guntur': 'Guntur',
            'guntur': 'Guntur',
            'karimnagar': 'Karimnagar',
            'khammam': 'Khammam',
            'nizamabad': 'Nizamabad',
            'nellore': 'Nellore',
            'tirupati': 'Tirupati',
            'kadapa': 'Kadapa',
        }
        
        # Check for common typos first
        for typo, correct in location_corrections.items():
            pattern = r'\b' + re.escape(typo) + r'\b'
            if re.search(pattern, text_lower):
                return correct
        
        # Get all cities and districts from our database
        hospitals = Hospital.objects.values_list('city', 'state', 'district').distinct()
        locations = set()
        
        for city, state, district in hospitals:
            # Add cities
            if city:
                locations.add(city.lower())
            # Add districts
            if district:
                locations.add(district.lower())
        
        # Check if any known location is mentioned (exact match)
        for location in locations:
            # Use word boundary to match whole words
            pattern = r'\b' + re.escape(location) + r'\b'
            if re.search(pattern, text_lower):
                return location.title()
        
        # Try common patterns for location
        location_patterns = [
            r'(?:i am (?:in|at|from)|i live in|located in|my location is|im in) ([\w\s]+)',
            r'(?:near|around|in|at) ([\w\s]+)',
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text_lower)
            if match:
                extracted = match.group(1).strip().title()
                # Check if extracted text matches any known location
                if extracted.lower() in locations:
                    return extracted
                # Check if it's a typo
                for typo, correct in location_corrections.items():
                    if extracted.lower() == typo:
                        return correct
        
        return None
    
    @staticmethod
    def find_nearby_hospitals(disease, user_lat, user_lon, user_location_text=None, max_distance=50):
        """Find hospitals near user location that can treat the predicted disease"""
        
        try:
            # Get all hospitals with the required specialization
            specialty = disease.specialty_required
            
            # Search by specialty
            hospitals = Hospital.objects.filter(
                Q(specializations__specialty_name__icontains=specialty) |
                Q(specializations__specialty_name__icontains=specialty.split()[0])
            ).distinct()
            
            # If location text is provided, filter by city/district
            if user_location_text:
                hospitals = hospitals.filter(
                    Q(city__icontains=user_location_text) |
                    Q(district__icontains=user_location_text)
                )
            
            # Calculate distances if coordinates provided
            hospital_list = []
            for hospital in hospitals:
                hospital_data = {
                    'hospital': hospital,
                    'distance': None,
                }
                
                if user_lat and user_lon and hospital.latitude and hospital.longitude:
                    distance = ChatbotEngine.calculate_distance(
                        user_lat, user_lon,
                        hospital.latitude, hospital.longitude
                    )
                    
                    # Filter by max distance
                    if distance <= max_distance:
                        hospital_data['distance'] = distance
                        hospital_list.append(hospital_data)
                else:
                    # Include hospitals even without exact coordinates
                    hospital_list.append(hospital_data)
            
            # Sort by distance if available, otherwise by rating
            hospital_list.sort(key=lambda x: (x['distance'] if x['distance'] is not None else 999, -x['hospital'].rating))
            
            return hospital_list[:5]  # Return top 5
            
        except Exception as e:
            print(f"Error finding hospitals: {e}")
            return []
    
    @staticmethod
    def extract_symptoms_from_text(text):
        """Extract symptoms from user input using intelligent text matching"""
        text_lower = text.lower()
        found_symptoms = []
        
        try:
            all_symptoms = Symptom.objects.all()
            for symptom in all_symptoms:
                symptom_lower = symptom.name.lower()
                
                # Use word boundary matching for exact symptom names
                # This prevents "pain" from matching "chest pain", "abdominal pain" etc.
                pattern = r'\b' + re.escape(symptom_lower) + r'\b'
                if re.search(pattern, text_lower):
                    found_symptoms.append(symptom)
                    continue
                
                # Also check for common symptom keywords if symptom name has multiple words
                # e.g., "chest pain" should match if user says "chest pain"
                words = symptom_lower.split()
                if len(words) >= 2:
                    # Check if all significant words appear together
                    if all(re.search(r'\b' + re.escape(w) + r'\b', text_lower) for w in words):
                        found_symptoms.append(symptom)
                        
        except Exception as e:
            print(f"Error extracting symptoms: {e}")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_symptoms = []
        for s in found_symptoms:
            if s.id not in seen:
                seen.add(s.id)
                unique_symptoms.append(s)
        
        return unique_symptoms
    
    @staticmethod
    def predict_disease(symptoms_list):
        """Predict diseases based on symptoms using disease-symptom correlations"""
        if not symptoms_list:
            return []
        
        disease_scores = {}
        
        try:
            # Get all disease-symptom relationships for given symptoms
            for symptom in symptoms_list:
                relationships = DiseaseSymptom.objects.filter(symptom=symptom).select_related('disease')
                
                for rel in relationships:
                    disease_id = rel.disease.id
                    
                    if disease_id not in disease_scores:
                        disease_scores[disease_id] = {
                            'disease': rel.disease,
                            'score': 0.0,
                            'count': 0
                        }
                    
                    # Weight the correlation strength
                    disease_scores[disease_id]['score'] += rel.correlation_strength
                    disease_scores[disease_id]['count'] += 1
            
            # Calculate confidence scores
            predictions = []
            for disease_id, data in disease_scores.items():
                # Average correlation strength normalized to confidence
                avg_confidence = (data['score'] / data['count']) if data['count'] > 0 else 0
                
                # Boost confidence based on number of matching symptoms
                symptom_boost = min((data['count'] / 5) * 0.2, 0.2)  # Max 20% boost
                final_confidence = min(avg_confidence + symptom_boost, 1.0)
                
                predictions.append({
                    'disease': data['disease'],
                    'confidence': final_confidence,
                    'matching_symptoms': data['count']
                })
            
            # Sort by confidence (descending)
            predictions.sort(key=lambda x: (-x['confidence'], -x['matching_symptoms']))
            return predictions[:5]  # Return top 5 predictions
        
        except Exception as e:
            print(f"Error in disease prediction: {e}")
            return []
    
    @staticmethod
    def process_user_message(session, user_message):
        """Process user message with dynamic conversation flow"""
        
        # Save user message first
        ChatMessage.objects.create(
            session=session,
            sender='user',
            message=user_message,
            message_type='text'
        )
        
        # Analyze user intent
        intent = ChatbotEngine.analyze_user_intent(user_message)
        
        # Extract symptoms
        extracted_symptoms = ChatbotEngine.extract_symptoms_from_text(user_message)
        
        # Add newly found symptoms to session
        for symptom in extracted_symptoms:
            if symptom not in session.symptoms.all():
                session.symptoms.add(symptom)
        
        bot_response = ""
        message_type = "text"
        state = session.conversation_state
        all_symptoms = list(session.symptoms.all())
        
        # Try to extract location
        location_text = ChatbotEngine.extract_location_from_text(user_message)
        if location_text and not session.user_location:
            session.user_location = location_text
        
        # Debug: Check current state
        print(f"DEBUG: Current state: {state}, Symptoms count: {len(all_symptoms)}")
        
        # Check if user is restarting conversation with a greeting
        greeting_keywords = ['hello', 'hi', 'hey', 'start', 'restart', 'begin', 'new chat']
        is_greeting = any(keyword in user_message.lower() for keyword in greeting_keywords)
        
        # Reset state if user greets from a non-greeting state
        if is_greeting and state != 'greeting' and not extracted_symptoms:
            print(f"DEBUG: Resetting conversation - user greeted from state: {state}")
            session.conversation_state = 'greeting'
            session.symptoms.clear()
            session.predicted_disease = None
            session.user_location = ''  # Use empty string instead of None
            state = 'greeting'
            bot_response, message_type = ChatbotEngine.generate_contextual_response(
                session, user_message, [], intent
            )
            session.save()
            ChatMessage.objects.create(
                session=session,
                sender='bot',
                message=bot_response,
                message_type=message_type
            )
            return bot_response, message_type
        
        # Intelligent conversation flow
        if state == 'greeting':
            # Check if user is asking for hospitals directly without symptoms
            if intent['direct_hospital_query'] and not extracted_symptoms:
                if location_text:
                    # User wants hospitals and provided location
                    session.user_location = location_text
                    session.conversation_state = 'suggesting_hospitals'
                    
                    # Find general hospitals in the area (without disease specialization)
                    all_hospitals = Hospital.objects.filter(
                        Q(city__icontains=location_text) | Q(district__icontains=location_text)
                    ).order_by('-rating', '-emergency_available')[:5]
                    
                    if all_hospitals:
                        bot_response = f"🏥 **Top Hospitals in {location_text}:**\n\n"
                        
                        for idx, hospital in enumerate(all_hospitals, 1):
                            bot_response += f"{idx}. **{hospital.name}**\n"
                            bot_response += f"   📍 {hospital.address}\n"
                            bot_response += f"   ⭐ Rating: {hospital.rating}/5\n"
                            
                            if hospital.emergency_available:
                                bot_response += f"   🚨 24/7 Emergency Available\n"
                            
                            # Add specializations
                            specializations = hospital.specializations.all()[:3]
                            if specializations:
                                spec_list = ', '.join([s.specialty_name for s in specializations])
                                bot_response += f"   🏥 Specialties: {spec_list}\n"
                            
                            bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                        
                        bot_response += "\n💡 **Tip:** Tell me about your symptoms for personalized hospital recommendations based on your condition."
                        message_type = "hospital_list"
                    else:
                        bot_response = f"I couldn't find hospitals in {location_text}. Please try another city or district from Telangana or Andhra Pradesh."
                        message_type = "clarification"
                else:
                    # User wants hospitals but didn't specify location - ask for it
                    bot_response = ("I'd be happy to help you find hospitals! 🏥\n\n"
                                  "Please specify your location (city or district) from:\n"
                                  "• **Telangana** (e.g., Hyderabad, Warangal, Nizamabad)\n"
                                  "• **Andhra Pradesh** (e.g., Visakhapatnam, Vijayawada, Guntur)\n\n"
                                  "For example: 'hospitals in Hyderabad' or 'show hospitals in Vijayawada'")
                    message_type = "clarification"
                    session.conversation_state = 'asking_location'
            elif extracted_symptoms:
                # User already mentioned symptoms in first message
                for symptom in extracted_symptoms:
                    session.symptoms.add(symptom)
                
                bot_response, message_type = ChatbotEngine.generate_contextual_response(
                    session, user_message, extracted_symptoms, intent
                )
                
                # Update state based on symptom count
                if len(all_symptoms) >= 2:
                    session.conversation_state = 'analyzing_symptoms'
                else:
                    session.conversation_state = 'collecting_symptoms'
            else:
                bot_response, message_type = ChatbotEngine.generate_contextual_response(
                    session, user_message, extracted_symptoms, intent
                )
                session.conversation_state = 'collecting_symptoms'
        
        elif state == 'asking_location':
            # User was asked for location for hospital query
            if location_text:
                session.user_location = location_text
                session.conversation_state = 'suggesting_hospitals'
                
                all_hospitals = Hospital.objects.filter(
                    Q(city__icontains=location_text) | Q(district__icontains=location_text)
                ).order_by('-rating', '-emergency_available')[:5]
                
                if all_hospitals:
                    bot_response = f"🏥 **Top Hospitals in {location_text}:**\n\n"
                    
                    for idx, hospital in enumerate(all_hospitals, 1):
                        bot_response += f"{idx}. **{hospital.name}**\n"
                        bot_response += f"   📍 {hospital.address}\n"
                        bot_response += f"   ⭐ Rating: {hospital.rating}/5\n"
                        
                        if hospital.emergency_available:
                            bot_response += f"   🚨 24/7 Emergency Available\n"
                        
                        specializations = hospital.specializations.all()[:3]
                        if specializations:
                            spec_list = ', '.join([s.specialty_name for s in specializations])
                            bot_response += f"   🏥 Specialties: {spec_list}\n"
                        
                        bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                    
                    bot_response += "\n💡 **Tip:** Tell me about your symptoms for personalized hospital recommendations."
                    message_type = "hospital_list"
                else:
                    # Try fuzzy search for nearby cities/districts
                    all_locations = Hospital.objects.values_list('city', 'district').distinct()
                    available_locations = set()
                    for city, district in all_locations:
                        if city:
                            available_locations.add(city)
                        if district:
                            available_locations.add(district)
                    
                    bot_response = f"I couldn't find hospitals in '{location_text}'. \n\n"
                    bot_response += "📍 **Available locations:**\n"
                    for loc in sorted(list(available_locations))[:15]:
                        bot_response += f"• {loc}\n"
                    bot_response += "\nPlease choose from the above locations."
                    message_type = "clarification"
            else:
                bot_response = ("Please specify a location. For example:\n"
                              "• 'Hyderabad'\n"
                              "• 'hospitals in Vijayawada'\n"
                              "• 'show hospitals near Guntur'")
                message_type = "clarification"
        
        elif state in ['collecting_symptoms', 'analyzing_symptoms']:
            # Check if user is now asking for hospitals directly
            if intent['direct_hospital_query'] and not extracted_symptoms:
                if location_text:
                    # User switched to asking for hospitals
                    session.user_location = location_text
                    session.conversation_state = 'suggesting_hospitals'
                    
                    all_hospitals = Hospital.objects.filter(
                        Q(city__icontains=location_text) | Q(district__icontains=location_text)
                    ).order_by('-rating', '-emergency_available')[:5]
                else:
                    # Ask for location
                    bot_response = ("I'd be happy to help you find hospitals! 🏥\n\n"
                                  "Please specify your location. For example:\n"
                                  "• 'Hyderabad'\n"
                                  "• 'Vijayawada'\n"
                                  "• 'near Guntur'")
                    message_type = "clarification"
                    session.conversation_state = 'asking_location'
                    
                    ChatMessage.objects.create(
                        session=session,
                        sender='bot',
                        message=bot_response,
                        message_type=message_type
                    )
                    return bot_response, message_type
                
                all_hospitals = Hospital.objects.filter(
                    Q(city__icontains=location_text) | Q(district__icontains=location_text)
                ).order_by('-rating', '-emergency_available')[:5]
                
                if all_hospitals:
                    bot_response = f"🏥 **Top Hospitals in {location_text}:**\n\n"
                    
                    for idx, hospital in enumerate(all_hospitals, 1):
                        bot_response += f"{idx}. **{hospital.name}**\n"
                        bot_response += f"   📍 {hospital.address}\n"
                        bot_response += f"   ⭐ Rating: {hospital.rating}/5\n"
                        
                        if hospital.emergency_available:
                            bot_response += f"   🚨 24/7 Emergency Available\n"
                        
                        specializations = hospital.specializations.all()[:3]
                        if specializations:
                            spec_list = ', '.join([s.specialty_name for s in specializations])
                            bot_response += f"   🏥 Specialties: {spec_list}\n"
                        
                        bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                    
                    message_type = "hospital_list"
                else:
                    bot_response = f"I couldn't find hospitals in {location_text}. Please try another location."
                    message_type = "clarification"
            else:
                # Generate contextual response first
                bot_response, message_type = ChatbotEngine.generate_contextual_response(
                    session, user_message, extracted_symptoms, intent
                )
                
                print(f"DEBUG: Generated response type: {message_type}, Symptom count: {len(all_symptoms)}")
                
                # Check if user wants to proceed with current symptoms
                proceed_phrases = ['analyze now', 'proceed', 'thats enough', "that's enough", 
                                 'check these', 'only these', 'no more symptoms']
                should_proceed = any(phrase in user_message.lower() for phrase in proceed_phrases)
                
                # Check if we should analyze and predict
                should_predict = False
                if len(all_symptoms) >= 2 and (should_proceed or message_type == "analyzing"):
                    should_predict = True
                
                if should_predict:
                    predictions = ChatbotEngine.predict_disease(all_symptoms)
                    
                    if predictions:
                        message_type = "prediction"
                        bot_response = "🏥 **Based on your symptoms, here are possible conditions:**\n\n"
                        
                        for i, pred in enumerate(predictions[:3], 1):
                            confidence_pct = int(pred['confidence'] * 100)
                            disease = pred['disease']
                            
                            risk_emoji_map = {
                                'CRITICAL': '🔴',
                                'HIGH': '🟠',
                                'MODERATE': '🟡',
                                'LOW': '🟢'
                            }
                            risk_emoji = risk_emoji_map.get(disease.risk_level, '⚪')
                            
                            bot_response += f"{i}. {risk_emoji} **{disease.name}** ({confidence_pct}% match)\n"
                            bot_response += f"   • Specialist needed: {disease.specialty_required}\n\n"
                        
                        bot_response += "\n⚠️ **Important:** This is an AI assessment, not a diagnosis. Please consult a doctor.\n\n"
                        bot_response += "📍 **To find nearby hospitals, please share your location.**\n"
                        bot_response += "You can type any city or district from Telangana or Andhra Pradesh.\n"
                        bot_response += "Examples: Hyderabad, Vijayawada, Visakhapatnam, Warangal, Guntur, Karimnagar, Nellore, Tirupati, etc."
                        
                        # Save predictions
                        for idx, pred in enumerate(predictions[:3], 1):
                            PredictionHistory.objects.create(
                                session=session,
                                disease=pred['disease'],
                                confidence=pred['confidence'],
                                rank=idx,
                                is_final=(idx == 1)
                            )
                        
                        session.predicted_disease = predictions[0]['disease']
                        session.confidence_score = predictions[0]['confidence']
                        session.risk_level = predictions[0]['disease'].risk_level
                        session.conversation_state = 'asking_location'
        elif state == 'asking_location':
            if location_text:
                session.user_location = location_text
                session.conversation_state = 'suggesting_hospitals'
                
                if session.predicted_disease:
                    nearby_hospitals = ChatbotEngine.find_nearby_hospitals(
                        session.predicted_disease,
                        session.user_latitude,
                        session.user_longitude,
                        location_text
                    )
                    
                    if nearby_hospitals:
                        message_type = "recommendation"
                        bot_response = f"🏥 **Found hospitals in {location_text} for {session.predicted_disease.specialty_required}:**\n\n"
                        
                        for i, hospital_data in enumerate(nearby_hospitals, 1):
                            hospital = hospital_data['hospital']
                            distance = hospital_data['distance']
                            
                            bot_response += f"**{i}. {hospital.name}**\n"
                            bot_response += f"   📍 {hospital.city}, {hospital.district}\n"
                            if distance:
                                bot_response += f"   🚗 {distance} km away\n"
                            bot_response += f"   ⭐ {hospital.rating}/5 | 📞 {hospital.phone_number}\n"
                            if hospital.emergency_available:
                                bot_response += f"   🚨 24/7 Emergency\n"
                            bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                        
                        bot_response += "\n💡 Click on 'View Details' to see full hospital information, location map, and contact details."
                        session.conversation_state = 'completed'
                        session.is_completed = True
                    else:
                        bot_response = f"I couldn't find specialized hospitals in {location_text}. Try a nearby major city or browse our [Hospital Directory](/hospital/list/)."
                        message_type = "recommendation"
            else:
                bot_response = "I didn't catch your location. Please type your city or district name clearly.\n\n"
                bot_response += "**Telangana:** Hyderabad, Warangal, Karimnagar, Nizamabad, Khammam, Nalgonda, Medak, Adilabad, etc.\n\n"
                bot_response += "**Andhra Pradesh:** Vijayawada, Visakhapatnam, Guntur, Tirupati, Kakinada, Nellore, Kurnool, Anantapur, Rajahmundry, etc."
                message_type = "clarification"
        
        elif state == 'suggesting_hospitals':
            # User is asking another question after getting hospital recommendations
            
            # Check if they're asking for hospitals in a different location
            if intent['direct_hospital_query'] and location_text:
                session.user_location = location_text
                
                all_hospitals = Hospital.objects.filter(
                    Q(city__icontains=location_text) | Q(district__icontains=location_text)
                ).order_by('-rating', '-emergency_available')[:5]
                
                if all_hospitals:
                    bot_response = f"🏥 **Top Hospitals in {location_text}:**\n\n"
                    
                    for idx, hospital in enumerate(all_hospitals, 1):
                        bot_response += f"{idx}. **{hospital.name}**\n"
                        bot_response += f"   📍 {hospital.address}\n"
                        bot_response += f"   ⭐ Rating: {hospital.rating}/5\n"
                        
                        if hospital.emergency_available:
                            bot_response += f"   🚨 24/7 Emergency Available\n"
                        
                        specializations = hospital.specializations.all()[:3]
                        if specializations:
                            spec_list = ', '.join([s.specialty_name for s in specializations])
                            bot_response += f"   🏥 Specialties: {spec_list}\n"
                        
                        bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                    
                    bot_response += "\n💡 **Tip:** Tell me about your symptoms for personalized hospital recommendations based on your condition."
                    message_type = "hospital_list"
                else:
                    bot_response = f"I couldn't find hospitals in {location_text}. Please try another location."
                    message_type = "clarification"
            
            # Check if user wants to discuss symptoms now
            elif extracted_symptoms:
                bot_response = "I see you'd like to discuss your symptoms. Let me help you with that.\n\n"
                session.conversation_state = 'collecting_symptoms'
                session.predicted_disease = None
                
                for symptom in extracted_symptoms:
                    session.symptoms.add(symptom)
                
                contextual_response, msg_type = ChatbotEngine.generate_contextual_response(
                    session, user_message, extracted_symptoms, intent
                )
                bot_response += contextual_response
                message_type = msg_type
            
            # Generic follow-up question
            else:
                bot_response = "I've shown you the hospital recommendations. Would you like to:\n\n"
                bot_response += "• Tell me your symptoms for personalized recommendations\n"
                bot_response += "• Search hospitals in another location\n"
                bot_response += "• Browse our [Complete Hospital Directory](/hospital/list/)\n"
                bot_response += "• Start a new conversation (type 'hello' or 'restart')"
                message_type = "text"
        
        elif state == 'completed':
            # Handle various user intents after completing a consultation
            
            # Check if user wants hospitals in a new location
            if intent['direct_hospital_query'] and location_text:
                session.user_location = location_text
                session.conversation_state = 'suggesting_hospitals'
                
                all_hospitals = Hospital.objects.filter(
                    Q(city__icontains=location_text) | Q(district__icontains=location_text)
                ).order_by('-rating', '-emergency_available')[:5]
                
                if all_hospitals:
                    bot_response = f"🏥 **Top Hospitals in {location_text}:**\n\n"
                    
                    for idx, hospital in enumerate(all_hospitals, 1):
                        bot_response += f"{idx}. **{hospital.name}**\n"
                        bot_response += f"   📍 {hospital.address}\n"
                        bot_response += f"   ⭐ Rating: {hospital.rating}/5\n"
                        
                        if hospital.emergency_available:
                            bot_response += f"   🚨 24/7 Emergency Available\n"
                        
                        specializations = hospital.specializations.all()[:3]
                        if specializations:
                            spec_list = ', '.join([s.specialty_name for s in specializations])
                            bot_response += f"   🏥 Specialties: {spec_list}\n"
                        
                        bot_response += f"   🔗 [View Details](/hospital/{hospital.id}/)\n\n"
                    
                    message_type = "hospital_list"
                else:
                    bot_response = f"I couldn't find hospitals in {location_text}."
                    message_type = "clarification"
            
            # Check if user has new symptoms
            elif extracted_symptoms:
                # User has new symptoms, restart
                bot_response = "I see you have new symptoms. Let me help you with a fresh assessment.\n\n"
                session.conversation_state = 'collecting_symptoms'
                session.predicted_disease = None
                session.symptoms.clear()
                
                for symptom in extracted_symptoms:
                    session.symptoms.add(symptom)
                
                contextual_response, msg_type = ChatbotEngine.generate_contextual_response(
                    session, user_message, extracted_symptoms, intent
                )
                bot_response += contextual_response
                message_type = msg_type
            
            else:
                bot_response = "Would you like to:\n"
                bot_response += "• Start a new health consultation\n"
                bot_response += "• Search hospitals in any location\n"
                bot_response += "• Browse [Hospital Directory](/hospital/list/)\n"
                bot_response += "• Type 'hello' to restart"
                message_type = "text"
        
        else:
            # Fallback for any unhandled state
            print(f"WARNING: Unhandled state '{state}' - resetting to greeting")
            session.conversation_state = 'greeting'
            bot_response = "Let me help you. You can:\n"
            bot_response += "• Tell me your symptoms for health assessment\n"
            bot_response += "• Ask for hospital recommendations in your area\n"
            bot_response += "• Type 'hello' to start fresh"
            message_type = "text"
        
        # Save bot message
        ChatMessage.objects.create(
            session=session,
            sender='bot',
            message=bot_response,
            message_type=message_type
        )
        
        session.updated_at = datetime.now()
        session.save()
        
        return bot_response, message_type


# Views for templates
def index(request):
    """Homepage"""
    featured_hospitals = Hospital.objects.filter(is_featured=True)[:6]
    context = {
        'featured_hospitals': featured_hospitals,
    }
    return render(request, 'chatbot/index.html', context)


def about(request):
    """About page"""
    return render(request, 'chatbot/about.html')


def how_it_works(request):
    """How it works page"""
    return render(request, 'chatbot/how_it_works.html')


@require_http_methods(["GET", "POST"])
def chatbot_interface(request):
    """Main chatbot interface"""
    
    if request.method == 'GET':
        session_id = str(uuid.uuid4())
        chat_session = ChatSession.objects.create(
            session_id=session_id,
            user=request.user if request.user.is_authenticated else None
        )
        
        context = {
            'session_id': session_id,
            'session': chat_session,
        }
        return render(request, 'chatbot/chat.html', context)
    
    return redirect('chatbot:index')


@csrf_exempt
@require_http_methods(["POST"])
def process_message(request):
    """API endpoint to process chat messages"""
    
    try:
        data = json.loads(request.body)
        session_id = data.get('session_id')
        message = data.get('message', '').strip()
        
        if not message:
            return JsonResponse({
                'error': 'Message cannot be empty'
            }, status=400)
        
        # Get or create session
        try:
            session = ChatSession.objects.get(session_id=session_id)
        except ChatSession.DoesNotExist:
            return JsonResponse({
                'error': 'Invalid session'
            }, status=400)
        
        # Process message using ChatbotEngine
        response, message_type = ChatbotEngine.process_user_message(session, message)
        
        return JsonResponse({
            'response': response,
            'message_type': message_type,
            'session_id': session_id,
            'symptoms_count': session.symptoms.count(),
        })
    
    except json.JSONDecodeError:
        return JsonResponse({
            'error': 'Invalid JSON'
        }, status=400)
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        print(f"ERROR in process_message: {error_details}")
        return JsonResponse({
            'error': str(e),
            'details': error_details
        }, status=500)


@require_http_methods(["GET"])
def get_session_data(request, session_id):
    """Get session data"""
    
    try:
        session = ChatSession.objects.get(session_id=session_id)
    except ChatSession.DoesNotExist:
        return JsonResponse({'error': 'Session not found'}, status=404)
    
    messages = session.messages.all().values('sender', 'message', 'created_at')
    symptoms = session.symptoms.all().values_list('name', flat=True)
    
    prediction_data = None
    if session.predicted_disease:
        prediction_data = {
            'disease': session.predicted_disease.name,
            'confidence': session.confidence_score,
            'risk_level': session.risk_level,
        }
    
    return JsonResponse({
        'session_id': session_id,
        'messages': list(messages),
        'symptoms': list(symptoms),
        'prediction': prediction_data,
        'created_at': session.created_at.isoformat(),
    })


def symptom_list(request):
    """List all symptoms"""
    category = request.GET.get('category', '')
    
    query = Symptom.objects.all()
    if category:
        query = query.filter(category=category)
    
    categories = Symptom.objects.values_list('category', flat=True).distinct()
    
    context = {
        'symptoms': query,
        'categories': categories,
        'selected_category': category,
    }
    return render(request, 'chatbot/symptom_list.html', context)


def disease_detail(request, disease_id):
    """Disease detail page"""
    disease = get_object_or_404(Disease, id=disease_id)
    
    context = {
        'disease': disease,
        'related_hospitals': Hospital.objects.filter(
            specializations__specialty_name__icontains=disease.specialty_required
        ).distinct()[:5],
    }
    return render(request, 'chatbot/disease_detail.html', context)


@require_http_methods(["POST"])
def submit_feedback(request):
    """Submit feedback for a session"""
    
    try:
        data = json.loads(request.body)
        session_id = data.get('session_id')
        helpful = data.get('helpful')
        rating = data.get('rating')
        comments = data.get('comments', '')
        
        session = ChatSession.objects.get(session_id=session_id)
        
        feedback, created = Feedback.objects.get_or_create(
            session=session,
            defaults={
                'helpful': helpful,
                'rating': rating,
                'comments': comments,
            }
        )
        
        if not created:
            feedback.helpful = helpful
            feedback.rating = rating
            feedback.comments = comments
            feedback.save()
        
        return JsonResponse({'success': True})
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
