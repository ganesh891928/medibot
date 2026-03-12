"""
Django signals for chatbot_app
Handles automatic actions when models are saved or deleted
"""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import ChatSession, Feedback


@receiver(post_save, sender=Feedback)
def update_session_completion(sender, instance, created, **kwargs):
    """
    Update ChatSession completion status when feedback is provided.
    Mark session as completed when user provides feedback.
    """
    if created and instance.session:
        # Mark the session as completed
        session = instance.session
        session.is_completed = True
        session.save(update_fields=['is_completed', 'updated_at'])


@receiver(post_save, sender=ChatSession)
def initialize_session_data(sender, instance, created, **kwargs):
    """
    Initialize session data when a new ChatSession is created.
    Set default values and prepare for data collection.
    """
    if created:
        # Session is automatically ready for data collection
        # Additional initialization logic can be added here
        pass
