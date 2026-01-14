from django.db import models
from django.contrib.auth.models import User
from datetime import date



class Patient(models.Model):

    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Others', 'Others'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)

    name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=15)
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )
    address = models.TextField()
    date_of_birth = models.DateField(null=True, blank=True)
    last_visit = models.DateField(null=True, blank=True)

    # ✅ Profile photo upload
    profile_photo = models.ImageField(upload_to="patient_profiles/", null=True, blank=True)

    def age(self):
        if self.date_of_birth:
            today = date.today()
            age = today.year - self.date_of_birth.year
            if (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day):
                age -= 1
            return age
        return "-"

    def __str__(self):
        return self.name