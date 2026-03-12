from django.contrib import admin
from .models import Symptom, Disease, DiseaseSymptom, ChatSession, ChatMessage, Feedback, PredictionHistory


@admin.register(Symptom)
class SymptomAdmin(admin.ModelAdmin):
    """Admin configuration for Symptom model"""
    list_display = ['name', 'category', 'severity_indicator']
    list_filter = ['category', 'severity_indicator']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description')
        }),
        ('Classification', {
            'fields': ('category', 'severity_indicator')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    """Admin configuration for Disease model"""
    list_display = ['name', 'risk_level', 'specialty_required']
    list_filter = ['risk_level', 'specialty_required']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Disease Information', {
            'fields': ('name', 'description')
        }),
        ('Classification', {
            'fields': ('risk_level', 'specialty_required')
        }),
        ('Medical Guidance', {
            'fields': ('treatment_overview', 'when_to_see_doctor')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DiseaseSymptom)
class DiseaseSymptomAdmin(admin.ModelAdmin):
    """Admin configuration for DiseaseSymptom (junction) model"""
    list_display = ['disease', 'symptom', 'correlation_strength']
    list_filter = ['disease', 'correlation_strength']
    search_fields = ['disease__name', 'symptom__name']
    ordering = ['-correlation_strength']
    
    fieldsets = (
        ('Disease-Symptom Mapping', {
            'fields': ('disease', 'symptom')
        }),
        ('Correlation', {
            'fields': ('correlation_strength',),
            'description': 'How strongly this symptom indicates this disease (0.0 - 1.0)'
        }),
    )


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """Admin configuration for ChatSession model"""
    list_display = ['session_id', 'risk_level', 'is_completed', 'predicted_disease', 'created_at']
    list_filter = ['risk_level', 'is_completed', 'created_at']
    search_fields = ['session_id', 'user_location']
    readonly_fields = ['session_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Session Information', {
            'fields': ('user', 'session_id')
        }),
        ('Symptoms & Prediction', {
            'fields': ('symptoms', 'predicted_disease', 'risk_level')
        }),
        ('Analysis Results', {
            'fields': ('confidence_score',)
        }),
        ('Location & Status', {
            'fields': ('user_location', 'is_completed')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing object
            return self.readonly_fields + ['symptoms', 'predicted_disease', 'risk_level']
        return self.readonly_fields


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """Admin configuration for ChatMessage model"""
    list_display = ['session', 'sender', 'message_type', 'created_at']
    list_filter = ['sender', 'message_type', 'created_at']
    search_fields = ['session__session_id', 'message']
    readonly_fields = ['created_at', 'session', 'sender']
    
    fieldsets = (
        ('Message Information', {
            'fields': ('session', 'sender', 'message')
        }),
        ('Classification', {
            'fields': ('message_type',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing message
            return self.readonly_fields + ['message', 'message_type']
        return self.readonly_fields


@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    """Admin configuration for PredictionHistory model"""
    list_display = ['session', 'disease', 'rank', 'confidence', 'is_final']
    list_filter = ['is_final', 'rank']
    search_fields = ['session__session_id', 'disease__name']
    ordering = ['session', 'rank']
    
    fieldsets = (
        ('Prediction Information', {
            'fields': ('session', 'disease')
        }),
        ('Ranking & Confidence', {
            'fields': ('rank', 'confidence', 'is_final')
        }),
    )


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """Admin configuration for Feedback model"""
    list_display = ['session', 'rating', 'accurate', 'helpful', 'created_at']
    list_filter = ['rating', 'accurate', 'helpful', 'created_at']
    search_fields = ['session__session_id', 'actual_diagnosis', 'comments']
    readonly_fields = ['created_at', 'session']
    
    fieldsets = (
        ('Feedback Information', {
            'fields': ('session',)
        }),
        ('User Assessment', {
            'fields': ('accurate', 'helpful', 'rating', 'comments')
        }),
        ('Diagnosis Information', {
            'fields': ('actual_diagnosis',)
        }),
        ('Timestamp', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing feedback
            return self.readonly_fields + ['session']
        return self.readonly_fields
