from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PatientProfileForm

from django.http import HttpResponse
from django.conf import settings
import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from patient.models import Patient
from reports.models import MedicalReport
from .models import Patient
from .forms import PatientForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from .models import Patient
from doctor.models import Doctor, Appointment
import json



def is_admin(user):
    return user.is_superuser or user.is_staff


def is_doctor(user):
    return hasattr(user, "doctor")


# ✅ Admin + Doctor can view list
@login_required
def patient_list(request):
    if is_admin(request.user):
        patients = Patient.objects.all().order_by("-last_visit")
    elif is_doctor(request.user):
        doctor = request.user.doctor
        # If your Patient model does NOT have doctor field, then show all
        patients = Patient.objects.all().order_by("-last_visit")
    else:
        messages.error(request, "You are not allowed to view patient list.")
        return redirect("patient:login")

    return render(request, "patient/patient_list.html", {"patients": patients})


# ✅ Admin only: add
@login_required
@user_passes_test(is_admin)
def patient_add(request):
    if request.method == "POST":
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient added successfully.")
            return redirect("patient:patient_list")
    else:
        form = PatientForm()
    return render(request, "patient/patient_form.html", {"form": form})


# ✅ Admin only: edit
@login_required
@user_passes_test(is_admin)
def patient_edit(request, id):
    patient = get_object_or_404(Patient, id=id)
    if request.method == "POST":
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Patient updated successfully.")
            return redirect("patient:patient_list")
    else:
        form = PatientForm(instance=patient)
    return render(request, "patient/patient_form.html", {"form": form})


# ✅ Admin only: delete
@login_required
@user_passes_test(is_admin)
def patient_delete(request, id):
    patient = get_object_or_404(Patient, id=id)
    if request.method == "POST":
        patient.delete()
        messages.success(request, "Patient deleted successfully.")
        return redirect("patient:patient_list")
    return render(request, "patient/patient_delete.html", {"patient": patient})






from .forms import (
    PatientForm,
    PatientRegisterForm,
    PatientLoginForm,
    AppointmentRequestForm,
)
from .models import Patient
from doctor.models import Doctor, Appointment


# ---------------- Patient Register ----------------
def patient_register(request):
    if request.method == "POST":
        form = PatientRegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                return render(request, "patient/register.html", {"form": form})

            # ✅ Create login user
            user = User.objects.create_user(username=username, password=password)

            # ✅ Create patient record linked to this user
            patient = form.save(commit=False)
            patient.user = user
            patient.save()

            messages.success(request, "Registration successful. Please login.")
            return redirect("patient:login")
        else:
            # ✅ This will show the exact validation errors on page
            messages.error(request, "Please correct the errors below.")
    else:
        form = PatientRegisterForm()

    return render(request, "patient/register.html", {"form": form})

# ---------------- Patient Login ----------------
def patient_login(request):
    if request.method == "POST":
        form = PatientLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data["username"],
                password=form.cleaned_data["password"],
            )
            if user:
                login(request, user)
                messages.info(request, f"Welcome to your dashboard {user.first_name}!")
                return redirect("patient:dashboard")
            messages.error(request, "Invalid username or password.")
    else:
        form = PatientLoginForm()

    return render(request, "patient/login.html", {"form": form})


# ---------------- Patient Dashboard ----------------

@login_required
def patient_dashboard(request):
    # Get logged-in patient
    patient = get_object_or_404(Patient, user=request.user)

   

    # Get the disease query
    query = (request.GET.get("disease") or "").strip().lower()

    # All verified doctors
    verified_doctors = Doctor.objects.filter(verified=True)

    # Load disease → specialist mapping from JSON
    disease_specialist_map = {}
    json_path = os.path.join(settings.BASE_DIR, "patient/static/patient/disease_specialist.json")
    if os.path.exists(json_path):
        with open(json_path, "r") as f:
            disease_specialist_map = json.load(f)

    suggested_doctors = Doctor.objects.none()  # Default empty
    suggested_specialist = None

    if query:
        # Find the specialist for the disease
        specialist = disease_specialist_map.get(query)
        if specialist:
            suggested_specialist = specialist
            # Filter verified doctors with this specialization
            suggested_doctors = verified_doctors.filter(specialization__icontains=specialist)

    # Patient stats
    my_appointments_count = Appointment.objects.filter(patient=patient).count()
    my_pending_count = Appointment.objects.filter(patient=patient, status="Pending").count()

    return render(request, "patient/dashboard.html", {
        "patient": patient,
        "verified_doctors": verified_doctors,       # All verified doctors (for total & table)
        "suggested_doctors": suggested_doctors,     # Suggested doctors for the disease
        "query": query,
        "suggested_specialist": suggested_specialist,
        "my_appointments_count": my_appointments_count,
        "my_pending_count": my_pending_count,
    })

# ---------------- Request Appointment ----------------
@login_required
def request_appointment(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id, verified=True)
    patient = get_object_or_404(Patient, user=request.user)

    if request.method == "POST":
        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.doctor = doctor
            appt.patient = patient
            appt.status = "Pending"
            appt.save()
            messages.success(request, "Appointment request sent.")
            return redirect("patient:dashboard")
    else:
        form = AppointmentRequestForm()

    return render(
        request,
        "patient/request_appointment.html",
        {"form": form, "doctor": doctor},
    )




@login_required
def patient_profile(request):
    patient = get_object_or_404(Patient, user=request.user)

    if request.method == "POST":
        # ✅ important: request.FILES
        form = PatientProfileForm(request.POST, request.FILES, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("patient:profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PatientProfileForm(instance=patient)

    return render(request, "patient/profile.html", {"patient": patient, "form": form})




@login_required
def patient_appointments(request):
    patient = get_object_or_404(Patient, user=request.user)

    appointments = Appointment.objects.filter(patient=patient).order_by("-appointment_date")

    return render(request, "patient/appointments.html", {
        "patient": patient,
        "appointments": appointments
    })



@login_required
def patient_history(request):
    patient = request.user.patient  # Assuming a one-to-one relationship between User and Patient model

    # Get the reports related to the patient
    reports = MedicalReport.objects.filter(patient=patient)

    return render(request, 'doctor/patient_history.html', {
        'patient': patient,
        'reports': reports,
    })


@login_required
def patient_reports(request):
    # Get the logged-in patient's information
    patient = get_object_or_404(Patient, user=request.user)
    
    # Fetch all the reports associated with the patient
    reports = MedicalReport.objects.filter(patient=patient)
    
    return render(request, 'patient/reports.html', {
        'patient': patient,
        'reports': reports  # Pass the reports to the template
    })





def download_report(request, report_id):
    # Get the report object
    report = get_object_or_404(MedicalReport, id=report_id)

    # Ensure the report file exists
    if report.report_file:
        file_path = report.report_file.path
        if os.path.exists(file_path):
            # Open the file in binary mode and prepare it for downloading
            with open(file_path, 'rb') as file:
                response = HttpResponse(file.read())
                response['Content-Type'] = 'application/octet-stream'  # For binary files
                response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                return response

    # If no file is found, return an error or redirect
    return HttpResponse("File not found or unavailable.", status=404)





def patient_logout(request):
    logout(request)
    return redirect("patient:login")