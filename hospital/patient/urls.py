from django.urls import path
from . import views

app_name = "patient"

urlpatterns = [
    # admin / doctor
    path("", views.patient_list, name="patient_list"),
    path("add/", views.patient_add, name="patient_add"),
    path("edit/<int:id>/", views.patient_edit, name="patient_edit"),
    path("delete/<int:id>/", views.patient_delete, name="patient_delete"),

    # patient auth
    path("register/", views.patient_register, name="register"),
    path("login/", views.patient_login, name="login"),
    path("dashboard/", views.patient_dashboard, name="dashboard"),
path("profile/", views.patient_profile, name="profile"),
path("appointments/", views.patient_appointments, name="appointments"),
path('reports/', views.patient_reports, name='reports'),
 path('history/', views.patient_history, name='patient_history'),
path('download_report/<int:report_id>/', views.download_report, name='download_report'),
    path("appointment/request/<int:doctor_id>/", views.request_appointment, name="request_appointment"),
     path("logout/", views.patient_logout, name="logout"),
]
