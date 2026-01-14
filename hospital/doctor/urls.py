from django.urls import path
from . import views

app_name = "doctor"

urlpatterns = [
    path('register/', views.doctor_register, name='register'),
    path('login/', views.doctor_login, name='login'),
    path('logout/', views.doctor_logout, name='logout'),

    path('dashboard/', views.doctor_dashboard, name='dashboard'),
    path('appointments/', views.appointments, name='appointments'),
    path('patients/', views.patients, name='patients'),
    path('profile/', views.doctor_profile, name='profile'),
    path('patient/<int:patient_id>/history/', views.patient_history, name='patient_history'),

]
