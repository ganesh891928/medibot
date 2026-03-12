from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('how-it-works/', views.how_it_works, name='how_it_works'),
    path('chat/', views.chatbot_interface, name='chat'),
    path('api/process-message/', views.process_message, name='process_message'),
    path('api/session/<str:session_id>/', views.get_session_data, name='get_session_data'),
    path('api/feedback/', views.submit_feedback, name='submit_feedback'),
    path('symptoms/', views.symptom_list, name='symptom_list'),
    path('disease/<int:disease_id>/', views.disease_detail, name='disease_detail'),
]
