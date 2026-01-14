from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("write/<int:appointment_id>/", views.write_report, name="write_report"),
]
