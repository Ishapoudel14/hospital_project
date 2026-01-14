from django import forms
from django.contrib.auth.models import User
from .models import Doctor
import re
from django.core.exceptions import ValidationError


class DoctorRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    phone = forms.CharField()
    license_certificate = forms.ImageField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()

        # ✅ must be exactly 10 digits
        if not re.fullmatch(r"\d{10}", phone):
            raise ValidationError("Phone number must be exactly 10 digits.")

        return phone



class DoctorLoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ["specialization", "phone", "profile_photo"]
