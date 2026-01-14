from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .forms import DoctorRegistrationForm, DoctorLoginForm
from .models import Doctor, Appointment
from patient.models import Patient

from .forms import DoctorProfileForm
from datetime import timedelta
from django.shortcuts import get_object_or_404
from reports.models import MedicalReport
from django.contrib.auth.models import User

# ---------------- Doctor Registration ----------------



def doctor_register(request):
    if request.method == "POST":
        form = DoctorRegistrationForm(request.POST, request.FILES)

        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            email = form.cleaned_data.get("email")

            # ✅ prevent duplicate usernames
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                return render(request, "doctor/register.html", {"form": form})

            # ✅ create auth user
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email
            )

            # ✅ create doctor profile (admin will fill full_name & specialization)
            Doctor.objects.create(
                user=user,
                phone=form.cleaned_data["phone"],
                license_certificate=form.cleaned_data["license_certificate"],
                verified=False
            )

            messages.success(request, "Registration successful! Wait for admin verification.")
            return redirect("doctor:login")

        else:
            messages.error(request, "Please correct the errors below.")

    else:
        form = DoctorRegistrationForm()

    return render(request, "doctor/register.html", {"form": form})



# ---------------- Doctor Login ----------------
def doctor_login(request):
    if request.method == 'POST':
        form = DoctorLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)

            if user is not None:
                try:
                    doctor = Doctor.objects.get(user=user)

                    # ✅ FIX: CHECK BEFORE LOGIN
                    if not doctor.verified:
                        messages.error(
                            request,
                            "Your account is not verified yet. Please wait for admin approval."
                        )
                        return redirect('doctor:login')

                    # ✅ LOGIN ONLY IF VERIFIED
                    login(request, user)

                    messages.success(
                        request,
                        "You are verified by admin. Welcome to your dashboard!"
                    )

                    return redirect('doctor:dashboard')

                except Doctor.DoesNotExist:
                    messages.error(request, 'Doctor profile not found.')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = DoctorLoginForm()

    return render(request, 'doctor/login.html', {'form': form})



# ---------------- Doctor Logout ----------------
@login_required
def doctor_logout(request):
    logout(request)
    return redirect('doctor:login')


# ---------------- Dashboard ----------------
@login_required
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)

    # ✅ upcoming appointments for this doctor
    upcoming_appointments_qs = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__gte=timezone.now()
    ).order_by("appointment_date")

    # ✅ patients connected to this doctor via appointments
    patient_ids = Appointment.objects.filter(doctor=doctor).values_list("patient_id", flat=True).distinct()
    patients_qs = Patient.objects.filter(id__in=patient_ids).order_by("-last_visit")

    # ✅ unread messages (if your Message model has doctor FK)
   
    context = {
        "doctor": doctor,
        "total_patients": patients_qs.count(),
        "upcoming_appointments": upcoming_appointments_qs.count(),
      
        "patients": patients_qs[:10],
        "appointments": upcoming_appointments_qs[:10],
       
    }
    return render(request, "doctor/dashboard.html", context)
# ---------------- Appointments ----------------



@login_required
def appointments(request):
    doctor = get_object_or_404(Doctor, user=request.user)

    # ✅ Handle POST actions
    if request.method == "POST":
        appt_id = request.POST.get("appointment_id")
        action = request.POST.get("action")

        appt = get_object_or_404(Appointment, id=appt_id, doctor=doctor)

        if action == "approve":
            appt.status = "Approved"
            appt.save(update_fields=["status"])
            messages.success(request, "Appointment approved.")

        elif action == "complete":
            appt.status = "Completed"
            appt.save(update_fields=["status"])
            messages.success(request, "Appointment marked as completed.")

        elif action == "cancel":
            note = request.POST.get("doctor_note", "").strip()
            suggested = request.POST.get("suggested_date", "").strip()

            appt.status = "Cancelled"
            appt.doctor_note = note

            if suggested:
                appt.suggested_date = timezone.make_aware(
                    timezone.datetime.fromisoformat(suggested)
                )
            else:
                appt.suggested_date = None

            appt.save(update_fields=["status", "doctor_note", "suggested_date"])
            messages.success(request, "Appointment cancelled with note.")

        else:
            messages.error(request, "Invalid action.")

        return redirect("doctor:appointments")

    # ✅ GET request (page load)
    filter_option = request.GET.get("filter", "all")
    now = timezone.now()

    qs = Appointment.objects.filter(doctor=doctor).select_related("patient")

    if filter_option == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        qs = qs.filter(appointment_date__gte=start, appointment_date__lt=end)

    elif filter_option == "week":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=7)
        qs = qs.filter(appointment_date__gte=start, appointment_date__lt=end)

    elif filter_option == "upcoming":
        qs = qs.filter(appointment_date__gte=now)

    qs = qs.order_by("appointment_date")

    return render(request, "doctor/appointments.html", {
        "doctor": doctor,
        "appointments": qs,
        "filter_option": filter_option,
    })



# ---------------- Patients ----------------
@login_required
def patients(request):
    doctor = get_object_or_404(Doctor, user=request.user)

    # ✅ Get unique patients linked to this doctor through appointments
    patient_ids = Appointment.objects.filter(doctor=doctor).values_list("patient_id", flat=True).distinct()
    patients_qs = Patient.objects.filter(id__in=patient_ids).order_by("-last_visit")

    return render(request, "doctor/patients.html", {
        "doctor": doctor,
        "patients": patients_qs,
    })


# ---------------- Profile (upload photo here) ----------------

@login_required
def doctor_profile(request):
    doctor = get_object_or_404(Doctor, user=request.user)

    if request.method == "POST":
        form = DoctorProfileForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("doctor:profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = DoctorProfileForm(instance=doctor)

    return render(request, "doctor/profile.html", {"doctor": doctor, "form": form})




@login_required
def patient_history(request, patient_id):
    doctor = get_object_or_404(Doctor, user=request.user)

    # only allow viewing patients that have appointments with this doctor
    patient = get_object_or_404(Patient, id=patient_id)

    # Security check: patient must belong to doctor via appointment
    has_relation = Appointment.objects.filter(doctor=doctor, patient=patient).exists()
    if not has_relation:
        messages.error(request, "You are not allowed to view this patient.")
        return redirect("doctor:dashboard")

    # Fetch medical reports associated with the patient
    reports = MedicalReport.objects.filter(patient=patient)

    return render(request, "doctor/patient_history.html", {
        "doctor": doctor,
        "patient": patient,
        "reports": reports,  # Pass the reports to the template
    })