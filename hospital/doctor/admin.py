from django.contrib import admin
from .models import Doctor

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'specialization', 'verified')
    list_filter = ('verified', 'specialization')
    search_fields = ('user__username',)
