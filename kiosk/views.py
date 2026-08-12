from django.shortcuts import render, redirect
import pyotp
from .utils import citizen_login_required
import random

from .models import  *
import random
from django.shortcuts import render, redirect
from .models import CitizenRegistry

def entry_view(request):
    if request.method == "POST":
        identifier = request.POST['identifier'].strip()

        try:
            if identifier.isdigit() and len(identifier) == 12:
                registry = CitizenRegistry.objects.get(uid=identifier)
            else:
                registry = CitizenRegistry.objects.get(mobile=identifier)
        except CitizenRegistry.DoesNotExist:
            return render(request, 'entry.html', {
                'error': 'Citizen not found (demo registry)'
            })

        otp = random.randint(100000, 999999)

        request.session['demo_otp'] = str(otp)
        request.session['registry_id'] = registry.id

        # 👇 MAIN TAB MOVES HERE
        return redirect('verify_otp')

    return render(request, 'entry.html')

def demo_otp(request):
    otp = request.session.get('demo_otp')
    return render(request, 'demo_otp.html', {'otp': otp})

def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get('otp')
        demo_otp = request.session.get('demo_otp')
        registry_id = request.session.get('registry_id')

        # Safety check
        if not demo_otp or not registry_id:
            return render(request, 'verify_otp.html', {
                'error': 'Session expired. Please start again.'
            })

        # Simple OTP match (DEMO)
        if entered_otp != demo_otp:
            return render(request, 'verify_otp.html', {
                'error': 'Invalid OTP'
            })

        # Get registry record
        registry = CitizenRegistry.objects.get(id=registry_id)

        # Create or reuse Citizen
        citizen, _ = Citizen.objects.get_or_create(registry=registry)

        request.session['citizen_id'] = citizen.id

        return redirect('dashboard')

    return render(request, 'verify_otp.html')


@citizen_login_required
def dashboard(request):
    citizen_id = request.session.get("citizen_id")
    citizen = Citizen.objects.get(id=citizen_id)

    complaints = Complaint.objects.filter(citizen=citizen).order_by("-created_at")

    return render(request, "dashboard.html", {
        "citizen": citizen,
        "complaints": complaints,
    })

from django.shortcuts import render, redirect
from .models import Citizen, CitizenService, SubService, Complaint
@citizen_login_required
def register_complaint(request):
    citizen_id = request.session.get("citizen_id")
    citizen = Citizen.objects.get(id=citizen_id)

    citizen_services = CitizenService.objects.filter(citizen=citizen)

    if request.method == "POST":
        service_id = request.POST.get("service")
        sub_service_id = request.POST.get("sub_service")
        description = request.POST.get("description")
        document = request.FILES.get("document")

        citizen_service = CitizenService.objects.get(
            citizen=citizen, service_id=service_id
        )

        Complaint.objects.create(
            citizen=citizen,
            service=citizen_service.service,
            sub_service_id=sub_service_id,
            service_number=citizen_service.service_number,
            description=description,
            document=document,
        )

        return redirect("dashboard")

    return render(
        request,
        "register_complaint.html",
        {
            "citizen": citizen,
            "citizen_services": citizen_services,
        },
    )

from django.http import JsonResponse

def get_subservices(request):
    service_id = request.GET.get("service_id")
    sub_services = SubService.objects.filter(service_id=service_id)

    data = [
        {"id": s.id, "name": s.name}
        for s in sub_services
    ]
    return JsonResponse(data, safe=False)

from django.contrib.auth import logout
from django.shortcuts import redirect
@citizen_login_required
def logout_view(request):
    logout(request)
    return redirect("entry")  # change to your login page name

# kiosk/views_admin.py
from django.shortcuts import render, redirect
from .models import Employee, Complaint

from django.shortcuts import render, redirect
from django.db.models import Q
from .models import Employee


def admin_login(request):
    if request.method == "POST":
        identifier = request.POST.get("identifier")  # employee_id OR username
        password = request.POST.get("password")

        try:
            admin = Employee.objects.get(
                Q(employee_id=identifier) | Q(name__iexact=identifier),
                password=password,
                is_active=True
            )
        except Employee.DoesNotExist:
            return render(request, "admin_login.html", {
                "error": "Invalid Employee ID / Username or Password"
            })

        # Store session
        request.session["admin_id"] = admin.id
        request.session["admin_service_id"] = admin.service.id
        request.session["admin_service_name"] = admin.service.name
        request.session["admin_name"] = admin.name

        return redirect("admin_dashboard")

    return render(request, "admin_login.html")


from functools import wraps
from django.shortcuts import redirect

def admin_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("admin_id"):
            return redirect("admin_login")
        return view_func(request, *args, **kwargs)
    return wrapper

@admin_login_required
def admin_dashboard(request):
    admin_id = request.session.get("admin_id")
    service_id = request.session.get("admin_service_id")

    if not admin_id:
        return redirect("admin_login")

    complaints = Complaint.objects.filter(
        service_id=service_id
    ).select_related("citizen", "sub_service")

    return render(request, "admin_dashboard.html", {
        "complaints": complaints
    })


@admin_login_required
def admin_complaint_detail(request, complaint_id):
    admin = Employee.objects.get(id=request.session["admin_id"])

    complaint = get_object_or_404(
        Complaint,
        id=complaint_id,
        service_id=request.session["admin_service_id"]
    )

    if request.method == "POST":
        new_status = request.POST.get("status")
        remarks = request.POST.get("remarks", "")

        # Update complaint
        complaint.status = new_status
        complaint.remarks = remarks
        complaint.save()

        # 🔥 CREATE HISTORY RECORD
        ComplaintHistory.objects.create(
            complaint=complaint,
            updated_by=admin,
            action=new_status,
            remarks=remarks
        )

        return redirect("admin_complaint_detail", complaint_id=complaint.id)

    return render(request, "admin_complaint_detail.html", {
        "complaint": complaint,
        "history": complaint.history.select_related("updated_by").order_by("-updated_at")
    })




@admin_login_required
def admin_logout(request):
    request.session.flush()
    return redirect("admin_login")

from django.db.models import Count
from django.utils.timezone import now
from datetime import timedelta
from .models import Complaint, SubService


def admin_analytics_dashboard(request):
    admin_service_id = request.session.get("admin_service_id")

    if not admin_service_id:
        return redirect("admin_login")

    # Filter complaints for this admin's service
    complaints = Complaint.objects.filter(service_id=admin_service_id)

    # ---- Counts ----
    total = complaints.count()
    submitted = complaints.filter(status="Submitted").count()
    in_review = complaints.filter(status="In Review").count()
    resolved = complaints.filter(status="Resolved").count()
    rejected = complaints.filter(status="Rejected").count()

    # ---- Time-based ----
    today = now().date()
    this_month_start = today.replace(day=1)

    today_count = complaints.filter(created_at__date=today).count()
    month_count = complaints.filter(created_at__date__gte=this_month_start).count()

    # ---- Sub-service analytics ----
    sub_service_stats = (
        complaints
        .values("sub_service__name")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    return render(request, "admin_analytics.html", {
        "total": total,
        "submitted": submitted,
        "in_review": in_review,
        "resolved": resolved,
        "rejected": rejected,
        "today_count": today_count,
        "month_count": month_count,
        "sub_service_stats": sub_service_stats,
        "service_name": request.session.get("admin_service_name"),
    })

from .models import Complaint, ComplaintHistory, Employee

from django.shortcuts import get_object_or_404

@admin_login_required
def admin_update_complaint(request, complaint_id):
    admin_id = request.session.get("admin_id")
    admin = Employee.objects.get(id=admin_id)

    complaint = get_object_or_404(
        Complaint,
        id=complaint_id,
        service_id=admin.service_id
    )

    if request.method == "POST":
        new_status = request.POST.get("status")
        remarks = request.POST.get("remarks", "")

        # Update complaint
        complaint.status = new_status
        complaint.remarks = remarks
        complaint.save()

        # 🔥 CREATE AUDIT ENTRY
        ComplaintHistory.objects.create(
            complaint=complaint,
            updated_by=admin,
            action=new_status,
            remarks=remarks
        )

        return redirect("admin_dashboard")

    return render(request, "admin_complaint_detail.html", {
    "complaint": complaint,
    "history": complaint.history.select_related("updated_by").order_by("-updated_at"),
})

from django.shortcuts import render, get_object_or_404
from .models import Complaint, ComplaintHistory

@citizen_login_required
def citizen_complaint_detail(request, complaint_id):
    citizen_id = request.session.get("citizen_id")

    complaint = get_object_or_404(
        Complaint,
        id=complaint_id,
        citizen_id=citizen_id
    )

    history = (
        ComplaintHistory.objects
        .filter(complaint=complaint)
        .select_related("updated_by")
        .order_by("-updated_at")
    )

    return render(request, "citizen_complaint_detail.html", {
        "complaint": complaint,
        "history": history
    })
