# reports/models.py

from doctor.models import Appointment, Doctor
from patient.models import Patient  # Make sure Patient model is imported
from django.db import models

class MedicalReport(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    appointment = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    diagnosis = models.TextField()
    prescription = models.TextField(blank=True, null=True)
    report_file = models.FileField(upload_to='medical_reports/', blank=True, null=True)  # Optional: File upload
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Report for {self.patient.name} on {self.appointment.appointment_date.strftime('%Y-%m-%d')}"
