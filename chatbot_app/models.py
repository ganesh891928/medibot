from django.db import models
from django.contrib.auth.models import User
import json


class Symptom(models.Model):
    """Symptom master data"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=50, choices=[
        ('respiratory', 'Respiratory'),
        ('digestive', 'Digestive'),
        ('neurological', 'Neurological'),
        ('cardiovascular', 'Cardiovascular'),
        ('musculoskeletal', 'Musculoskeletal'),
        ('dermatological', 'Dermatological'),
        ('general', 'General'),
    ])
    severity_indicator = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Symptoms'
    
    def __str__(self):
        return self.name


class Disease(models.Model):
    """Disease master data"""
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField()
    symptoms = models.ManyToManyField(Symptom, through='DiseaseSymptom')
    risk_level = models.CharField(max_length=20, choices=[
        ('LOW', 'Low Risk'),
        ('MODERATE', 'Moderate Risk'),
        ('HIGH', 'High Risk'),
        ('CRITICAL', 'Critical'),
    ], default='MODERATE')
    specialty_required = models.CharField(max_length=100)
    treatment_overview = models.TextField(blank=True)
    when_to_see_doctor = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name


class DiseaseSymptom(models.Model):
    """Relationship between Disease and Symptom with correlation strength"""
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE)
    symptom = models.ForeignKey(Symptom, on_delete=models.CASCADE)
    correlation_strength = models.FloatField(default=0.5, help_text="0.0 to 1.0")
    
    class Meta:
        unique_together = ('disease', 'symptom')
    
    def __str__(self):
        return f"{self.disease.name} - {self.symptom.name}"


class ChatSession(models.Model):
    """Chat conversation session"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=100, unique=True)
    symptoms = models.ManyToManyField(Symptom, blank=True)
    predicted_disease = models.ForeignKey(Disease, on_delete=models.SET_NULL, 
                                         null=True, blank=True)
    risk_level = models.CharField(max_length=20, blank=True)
    user_location = models.CharField(max_length=100, blank=True)
    user_latitude = models.FloatField(null=True, blank=True)
    user_longitude = models.FloatField(null=True, blank=True)
    confidence_score = models.FloatField(default=0.0)
    conversation_state = models.CharField(max_length=50, default='greeting', choices=[
        ('greeting', 'Greeting'),
        ('collecting_symptoms', 'Collecting Symptoms'),
        ('analyzing_symptoms', 'Analyzing Symptoms'),
        ('asking_location', 'Asking Location'),
        ('suggesting_hospitals', 'Suggesting Hospitals'),
        ('completed', 'Completed'),
    ])
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Session {self.session_id}"


class ChatMessage(models.Model):
    """Individual chat messages"""
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=10, choices=[
        ('user', 'User'),
        ('bot', 'Bot'),
    ])
    message = models.TextField()
    message_type = models.CharField(max_length=20, choices=[
        ('text', 'Text'),
        ('prediction', 'Prediction'),
        ('recommendation', 'Recommendation'),
        ('clarification', 'Clarification'),
        ('symptom_suggestion', 'Symptom Suggestion'),
    ], default='text')
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.sender}: {self.message[:50]}"


class Feedback(models.Model):
    """User feedback on predictions and recommendations"""
    session = models.OneToOneField(ChatSession, on_delete=models.CASCADE)
    helpful = models.BooleanField(null=True)
    accurate = models.BooleanField(null=True)
    comments = models.TextField(blank=True)
    actual_diagnosis = models.CharField(max_length=200, blank=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Feedback for Session {self.session.session_id}"


class PredictionHistory(models.Model):
    """History of all predictions made"""
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    disease = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True)
    confidence = models.FloatField()
    rank = models.IntegerField()
    is_final = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.disease.name} - {self.confidence:.1%}"
