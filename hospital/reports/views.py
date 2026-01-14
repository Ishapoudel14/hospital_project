# In views.py
from django.shortcuts import render, get_object_or_404, redirect
from .models import MedicalReport
from .forms import MedicalReportForm  # Assuming you have a form for the report
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from doctor.models import Appointment, Doctor
from reports.models import MedicalReport
from patient.models import Patient
from django.shortcuts import render
from django.contrib import messages







@login_required
def write_report(request, appointment_id):
    # Get the appointment associated with this report
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Handle POST request to write a medical report
    if request.method == "POST":
        form = MedicalReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)  # Don't save yet
            report.appointment = appointment  # Link the report to the appointment
            report.doctor = request.user.doctor  # Assuming the logged-in user is a doctor
            report.patient = appointment.patient  # Link the report to the patient associated with the appointment

            report.save()  # Now save the report

            # Mark the appointment as completed
            appointment.status = "Completed"
            appointment.save()

            # Optionally, update the patient's last visit
            patient = appointment.patient
            patient.last_visit = appointment.appointment_date
            patient.save()

            messages.success(request, "Medical report saved successfully.")
            return redirect("doctor:appointments")  # Redirect to the appointments page
        else:
            messages.error(request, "Please fill in the required fields.")
    else:
        form = MedicalReportForm()

    return render(request, "reports/write_report.html", {"form": form, "appointment": appointment})


# View to show patient's medical history
def patient_history(request, patient_id):
    patient = Patient.objects.get(id=patient_id)  # Get the patient based on patient_id
    
    # Fetch the medical reports related to this patient
    reports = MedicalReport.objects.filter(patient=patient)

    # Pass the patient info and reports to the template
    return render(request, 'doctor/patient_history.html', {
        'patient': patient,
        'reports': reports
    })
