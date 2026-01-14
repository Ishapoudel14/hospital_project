from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    profile_photo = models.ImageField(upload_to="doctor_profiles/", blank=True, null=True)
    phone = models.CharField(max_length=15)
    license_certificate = models.FileField(upload_to='doctor/licenses/', null=True, blank=True)
    verified = models.BooleanField(default=False)


def __str__(self):
        return self.full_name

class Appointment(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ("Approved", "Approved"),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )

    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    patient = models.ForeignKey("patient.Patient", on_delete=models.CASCADE)
    appointment_date = models.DateTimeField()
    reason = models.TextField(blank=True)  # patient reason (already)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    doctor_note = models.TextField(blank=True, null=True)
suggested_date = models.DateTimeField(blank=True, null=True)

def __str__(self):
        return f"{self.patient.name} | {self.appointment_date.strftime('%Y-%m-%d %H:%M')}"
