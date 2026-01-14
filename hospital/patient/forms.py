from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
import re

from .models import Patient
from doctor.models import Appointment


# ✅ Admin CRUD form
class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ["name", "contact_number", "gender", "address", "date_of_birth", "last_visit"]


# ✅ Patient self-register form (creates User + Patient)
class PatientRegisterForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Patient
        fields = ["name", "contact_number", "gender", "address", "date_of_birth"]
        
    widgets = {
            "gender": forms.RadioSelect
        }
    def clean_contact_number(self):
        phone = (self.cleaned_data.get("contact_number") or "").strip()

        # ✅ must be exactly 10 digits
        if not re.fullmatch(r"\d{10}", phone):
            raise ValidationError("Contact number must be exactly 10 digits.")

        return phone


# ✅ Appointment request form (patient booking)
class AppointmentRequestForm(forms.ModelForm):
    appointment_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"})
    )

    class Meta:
        model = Appointment
        fields = ["appointment_date"]


# ✅ Patient Profile update form
class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            "name",
            "contact_number",
            "gender",
            "address",
            "date_of_birth",
            "profile_photo",
        ]


# ✅ Patient login form (must NOT be inside another class)
class PatientLoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
