from django.urls import path
from . import views

app_name = 'hospital'

urlpatterns = [
    path('', views.hospital_list, name='hospital_list'),
    path('<int:hospital_id>/', views.hospital_detail, name='hospital_detail'),
    path('search/disease/<str:disease_name>/', views.hospital_search_by_disease, name='search_by_disease'),
    path('emergency/', views.emergency_hospitals, name='emergency_hospitals'),
    path('featured/', views.featured_hospitals, name='featured_hospitals'),
    path('api/appointment/', views.book_appointment, name='book_appointment'),
    path('api/review/', views.submit_review, name='submit_review'),
    path('api/location/', views.get_hospitals_by_location, name='get_by_location'),
    path('api/<int:hospital_id>/specializations/', views.hospital_specialties, name='hospital_specialties'),
]
