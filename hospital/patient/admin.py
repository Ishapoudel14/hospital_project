from django.contrib import admin
from .models import Patient






@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "contact_number", "gender", "user")
    search_fields = ("name", "contact_number", "user__username")
