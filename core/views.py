import uuid
import qrcode
from io import BytesIO
from datetime import timedelta
from django.urls import reverse
from .models import LifeTagProfile, EmergencyAccessLog
from django.contrib import messages
from .models import LoginOTP
from django.conf import settings
from django.core.files import File
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from .models import MedicalRecord

from .models import LifeTagProfile, EmergencyAccessLog
from .forms import RegisterForm, ProfileForm
from .models import Product, Order




import requests

def get_location(ip):

    try:
        response = requests.get(f"http://ip-api.com/json/{ip}")
        data = response.json()

        city = data.get("city")
        country = data.get("country")

        if city and country:
            return f"{city}, {country}"

        return "Unknown"

    except:
        return "Unknown"



# ---------------------------
# QR GENERATION
# ---------------------------

def generate_qr(profile, request=None):

     
    base_url = "https://jazlyn-unchromed-crapulously.ngrok-free.dev"

    qr_url = f"{base_url}/id/{profile.short_id}/"

    qr = qrcode.make(qr_url)

    buffer = BytesIO()
    qr.save(buffer, format="PNG")

    file_name = f"{profile.user.username}_qr.png"
    profile.qr_code.save(file_name, File(buffer), save=True)
# ---------------------------
# HOME
# ---------------------------

def home(request):
    return render(request, 'home.html')


# ---------------------------
# REGISTER
# ---------------------------

from django.contrib import messages

from django.contrib import messages

def register(request):

    if request.method == "POST":

        uf = RegisterForm(request.POST)
        pf = ProfileForm(request.POST)

        if uf.is_valid() and pf.is_valid():

            phone = pf.cleaned_data.get("phone_number")

            # Check duplicate phone
            if LifeTagProfile.objects.filter(phone_number=phone).exists():
                messages.error(request, "Phone number already registered.")
                return render(request, "register.html", {
                    "uf": uf,
                    "pf": pf
                })

            valid_contacts = []

            for i in range(1, 6):
                name = request.POST.get(f"contact{i}_name")
                relation = request.POST.get(f"contact{i}_relation")
                phone_number = request.POST.get(f"contact{i}_phone")
                location = request.POST.get(f"contact{i}_location")

                if name and phone_number:
                    valid_contacts.append({
                        "name": name.strip(),
                        "relation": relation.strip() if relation else "",
                        "phone": phone_number.strip(),
                        "location": location.strip() if location else ""
                    })

            # Minimum 2 contacts required
            if len(valid_contacts) < 2:
                messages.error(request, "Minimum 2 emergency contacts required.")
                return render(request, "register.html", {
                    "uf": uf,
                    "pf": pf
                })

            # Create user
            user = User.objects.create_user(
                username=uf.cleaned_data["username"],
                password=uf.cleaned_data["password"]
            )

            profile = pf.save(commit=False)
            profile.user = user
            profile.token = uuid.uuid4()
            profile.save()

            from .models import EmergencyContact

            for index, contact in enumerate(valid_contacts):
                EmergencyContact.objects.create(
                    profile=profile,
                    name=contact["name"],
                    relation=contact["relation"],
                    phone_number=contact["phone"],
                    city=contact["location"],
                    priority=index + 1
                )

            generate_qr(profile)

            messages.success(request, "Successfully Registered ✅ Please login.")
            return redirect("login")

        else:
            messages.error(request, "Please correct the form errors.")

    else:
        uf = RegisterForm()
        pf = ProfileForm()

    return render(request, "register.html", {
        "uf": uf,
        "pf": pf
    })
# ---------------------------
# LOGIN
# ---------------------------

from django.contrib import messages
from .models import LoginOTP, LifeTagProfile
def login_view(request):

    step = "credentials"
    message = None
    masked_phone = None

    if request.method == "POST":

        current_step = request.POST.get("step")

        # -------------------------
        # STEP 1 – Username + Password
        # -------------------------
        if current_step == "credentials":

            user = authenticate(
                request,
                username=request.POST.get("username"),
                password=request.POST.get("password")
            )

            if user:
                request.session["temp_user_id"] = user.id
                step = "phone"
            else:
                message = "Invalid username or password."

        # -------------------------
        # STEP 2 – Send OTP to Registered Phone
        # -------------------------
        elif current_step == "phone":

            user_id = request.session.get("temp_user_id")

            if not user_id:
                return redirect("login")

            try:
                profile = LifeTagProfile.objects.get(user_id=user_id)
                phone_number = profile.phone_number

                otp_value = LoginOTP.generate_otp()

                # Delete old unused OTPs
                LoginOTP.objects.filter(
                    phone_number=phone_number,
                    otp_type="login",
                    is_verified=False
                ).delete()

                # Create new OTP
                LoginOTP.objects.create(
                    phone_number=phone_number,
                    otp=otp_value,
                    otp_type="login"
                )
                
                send_sms(phone_number, f"Your ApadMitra OTP is {otp_value}. Do not share.")

                request.session["otp_phone"] = phone_number
                step = "otp"

            except LifeTagProfile.DoesNotExist:
                message = "Profile not found."
                step = "credentials"

        # -------------------------
        # STEP 3 – OTP Verification
        # -------------------------
        elif current_step == "otp":
            phone_number = request.session.get("otp_phone")
            user_id = request.session.get("temp_user_id")

            if not phone_number or not user_id:
                return redirect("login")

            # 🔥 RESEND OTP
            if request.POST.get("resend"):

                otp_value = LoginOTP.generate_otp()

                LoginOTP.objects.create(
                    phone_number=phone_number,
                    otp=otp_value,
                    otp_type="login"
                )

                send_sms(
                    phone_number,
                    f"ApadMitra code: {otp_value}"
                )

                message = "OTP resent successfully"
                step = "otp"

            else:
                entered_otp = request.POST.get("otp")

                otp_record = LoginOTP.objects.filter(
                    phone_number=phone_number,
                    otp=entered_otp,
                    otp_type="login",
                    is_verified=False
                ).last()

                if otp_record and not otp_record.is_expired():

                    otp_record.is_verified = True
                    otp_record.save()

                    user = User.objects.get(id=user_id)
                    login(request, user)

                    request.session.pop("temp_user_id", None)
                    request.session.pop("otp_phone", None)

                    return redirect("dashboard")

                else:
                    message = "Invalid or expired OTP."
                    step = "otp"

    # -------------------------
    # MASK PHONE FOR DISPLAY
    # -------------------------

    if step == "phone":
        user_id = request.session.get("temp_user_id")

        if user_id:
            try:
                profile = LifeTagProfile.objects.get(user_id=user_id)
                number = profile.phone_number

                # Example: +91 96xxxxxx73
                masked_phone = "+91 " + number[:2] + "xxxxxx" + number[-2:]

            except LifeTagProfile.DoesNotExist:
                pass

    return render(request, "login.html", {
        "step": step,
        "message": message,
        "masked_phone": masked_phone
    })
# ---------------------------
# DASHBOARD
# ---------------------------

@login_required
@login_required
def dashboard(request):

    profile = get_object_or_404(LifeTagProfile, user=request.user)

    # ===============================
    # POST ACTIONS
    # ===============================
    if request.method == "POST":

        # Upload profile photo
        if "upload_photo" in request.POST:

            if request.FILES.get("profile_photo"):
                profile.profile_photo = request.FILES["profile_photo"]
                profile.save()

                messages.success(request, "Profile photo updated successfully.")

            return redirect("dashboard")


        # Regenerate token
        elif "regenerate_token" in request.POST:

            profile.token = uuid.uuid4()
            profile.qr_code = None
            profile.save()

            generate_qr(profile)

            messages.success(request, "QR regenerated successfully.")

            return redirect("dashboard")


        # Toggle status
        elif request.POST.get("toggle_status"):

            print("BEFORE:", profile.is_active)

            profile.is_active = not profile.is_active
            profile.save()

            print("AFTER:", profile.is_active)

            messages.success(request, "Status updated")

            return redirect("dashboard")



    # ===============================
    # Emergency link
    # ===============================
    emergency_link = request.build_absolute_uri(f"/e/{profile.token}/")


    # ===============================
    # Recent logs
    # ===============================
    logs = profile.access_logs.order_by("-accessed_at")[:5]

 
    # ===============================
# Medical Vault Stats
# ===============================

    total_records = MedicalRecord.objects.filter(profile=profile).count()
    recent_records = MedicalRecord.objects.filter(profile=profile).order_by("-updated_at")[:5]
    latest_record = MedicalRecord.objects.filter(profile=profile).order_by("-uploaded_at").first()


    # ===============================
    # Scan Time Calculation
    # ===============================
    last_scan = profile.access_logs.order_by("-accessed_at").first()

    recent_scan = False
    time_since_scan = None

    if last_scan:

        last_scan_time = timezone.localtime(last_scan.accessed_at)
        time_diff = timezone.now() - last_scan_time

        if time_diff <= timedelta(hours=24):
            recent_scan = True

        if time_diff.days > 0:
            time_since_scan = f"{time_diff.days} day(s) ago"

        elif time_diff.seconds // 3600 > 0:
            hours = time_diff.seconds // 3600
            time_since_scan = f"{hours} hour(s) ago"

        elif time_diff.seconds // 60 > 0:
            minutes = time_diff.seconds // 60
            time_since_scan = f"{minutes} minute(s) ago"

        else:
            time_since_scan = "Just now"


    return render(request, "dashboard.html", {
        "profile": profile,
        "logs": logs,
        "emergency_link": emergency_link,
        "recent_scan": recent_scan,
        "time_since_scan": time_since_scan,
        "total_records": total_records,
        "recent_records": recent_records,
        "latest_record": latest_record,
    })
# ---------------------------
# EMERGENCY PAGE
# ---------------------------



from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from .languages import LANG_DATA

from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse


def get_client_ip(request):
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


from datetime import timedelta
from django.utils import timezone

def emergency(request, token):

    profile = get_object_or_404(LifeTagProfile, token=token)

    if not profile.is_active:
        return render(request, "disabled.html")

    show_details = False
    otp_required = False
    message = None
    entered_otp = None
    entered_pin = None

    # ===============================
    # 🔹 GUIDE LOGIC (FIXED)
    # ===============================
    guide = request.GET.get("guide")
    guide_text = None   # 🔥 IMPORTANT FIX

    if guide == "chest":
        guide_text = [
            "Keep patient calm",
            "Loosen tight clothes",
            "Call ambulance immediately"
        ]

    elif guide == "unconscious":
        guide_text = [
            "Check breathing",
            "Place in recovery position",
            "Call ambulance"
        ]

    elif guide == "bleeding":
        guide_text = [
            "Apply pressure on wound",
            "Use clean cloth",
            "Stop bleeding quickly"
        ]

    elif guide == "seizure":
        guide_text = [
            "Do not hold the person",
            "Clear surroundings",
            "Turn to side after seizure"
        ]

    elif guide == "breathing":
        guide_text = [
            "Help sit upright",
            "Loosen clothing",
            "Call ambulance if severe"
        ]

    # ===============================
    # 🔹 IP LOGGING
    # ===============================
    ip_address = get_client_ip(request)
    location = get_location(ip_address)

    EmergencyAccessLog.objects.create(
        profile=profile,
        level_accessed="L1",
        ip_address=ip_address,
        location=location
    )

    # ===============================
    # 🔥 AUTO ALERT (DEMO MODE FIXED)
    # ===============================
    recent_scans = profile.access_logs.filter(
        accessed_at__gte=timezone.now() - timedelta(minutes=2)
    ).count()

    if recent_scans >= 2:
        contacts = profile.emergency_contacts.all()

        for contact in contacts:
            print(f"[AUTO ALERT] -> {contact.phone_number}")
            print(f"🚨 {profile.name} may be in emergency (Multiple scans)")

    # ===============================
    # 🔹 LANGUAGE
    # ===============================
    lang = request.GET.get("lang") or profile.language or "en"

    if lang not in LANG_DATA:
        lang = "en"

    translations = LANG_DATA[lang]

    # ===============================
    # 🔹 PRIMARY CONTACT
    # ===============================
    primary_contact = profile.emergency_contacts.order_by("priority").first()

    if not primary_contact:
        message = "No emergency contact configured."

        return render(request, "emergency.html", {
            "profile": profile,
            "show_details": False,
            "otp_required": False,
            "message": message,
            "guide_text": guide_text,
            "t": translations,
            "masked_phone": None
        })

    phone_number = primary_contact.phone_number
    masked_phone = "******" + phone_number[-3:]

    # ===============================
    # 🔹 GET – REQUEST OTP
    # ===============================
    if request.method == "GET":

        if request.GET.get("detailed") or request.GET.get("resend"):

            otp_required = True

            otp_value = LoginOTP.generate_otp()

            LoginOTP.objects.filter(
                phone_number=phone_number,
                otp_type="emergency",
                is_verified=False
            ).delete()

            LoginOTP.objects.create(
                phone_number=phone_number,
                otp=otp_value,
                otp_type="emergency"
            )

            # 🔥 DEMO MODE (NO SMS)
            print(f"[EMERGENCY OTP]: {otp_value}")

    # ===============================
    # 🔹 POST – VERIFY OTP / PIN
    # ===============================
    elif request.method == "POST":

        entered_otp = request.POST.get("otp")
        entered_pin = request.POST.get("pin")

        # 🔐 PIN LOGIN
        if entered_pin:

            if profile.pin_attempts >= 5:
                message = "Too many wrong PIN attempts. Use OTP."
                profile.pin_attempts = 0
                profile.save()
                otp_required = True

            elif entered_pin == profile.emergency_pin:
                profile.pin_attempts = 0
                profile.save()
                show_details = True

            else:
                profile.pin_attempts += 1
                profile.save()
                message = f"Wrong PIN. Attempts left: {5 - profile.pin_attempts}"
                otp_required = True

        # 🔐 OTP LOGIN
        elif entered_otp:

            otp_record = LoginOTP.objects.filter(
                phone_number=phone_number,
                otp=entered_otp,
                otp_type="emergency",
                is_verified=False
            ).last()

            if otp_record and not otp_record.is_expired():

                otp_record.is_verified = True
                otp_record.save()

                show_details = True
                profile.pin_attempts = 0
                profile.save()

                EmergencyAccessLog.objects.create(
                    profile=profile,
                    level_accessed="L2",
                    ip_address=ip_address
                )

            else:
                message = translations["invalid_otp"]
                otp_required = True

    # ===============================
    # 🔹 FINAL RENDER
    # ===============================
    return render(request, "emergency.html", {
        "profile": profile,
        "show_details": show_details,
        "otp_required": otp_required,
        "message": message,
        "guide_text": guide_text,
        "t": translations,
        "masked_phone": masked_phone
    })
# ---------------------------
# PRINTABLE CARD
# ---------------------------

@login_required
def printable_card(request):
    profile = get_object_or_404(LifeTagProfile, user=request.user)
    return render(request, 'print_card.html', {'profile': profile})


# ---------------------------
# LOGOUT
# ---------------------------

def logout_view(request):
    logout(request)
    return redirect('home')



from .models import EmergencyContact
from django.db import transaction


@login_required
def edit_profile(request):
    profile = get_object_or_404(LifeTagProfile, user=request.user)
    contacts = profile.emergency_contacts.order_by("priority")

    if request.method == "POST":

        form = ProfileForm(request.POST, instance=profile)

        if form.is_valid():

            # 🔹 Collect contacts first
            updated_contacts = []

            for i in range(1, 6):
                name = request.POST.get(f"contact{i}_name")
                relation = request.POST.get(f"contact{i}_relation")
                phone = request.POST.get(f"contact{i}_phone")
                location = request.POST.get(f"contact{i}_location")

                if name and phone:
                    updated_contacts.append({
                        "name": name.strip(),
                        "relation": relation.strip() if relation else "",
                        "phone": phone.strip(),
                        "location": location.strip() if location else ""
                    })

            # 🔴 Minimum 2 contacts required
            if len(updated_contacts) < 2:
                return render(request, "edit_profile.html", {
                    "form": form,
                    "contacts": contacts,
                    "error": "Minimum 2 emergency contacts required."
                })

            # 🔴 Maximum 5 safety
            if len(updated_contacts) > 5:
                updated_contacts = updated_contacts[:5]

            # 🔹 Atomic update
            with transaction.atomic():

                form.save()

                # Delete old contacts
                EmergencyContact.objects.filter(profile=profile).delete()

                # Re-create contacts with new priorities
                for index, contact in enumerate(updated_contacts):
                    EmergencyContact.objects.create(
                        profile=profile,
                        name=contact["name"],
                        relation=contact["relation"],
                        phone_number=contact["phone"],
                        city=contact["location"],
                        priority=index + 1
                    )

            return redirect("dashboard")

    else:
        form = ProfileForm(instance=profile)

    return render(request, "edit_profile.html", {
        "form": form,
        "contacts": contacts
    })


from django.http import JsonResponse
from .models import LoginOTP

def send_otp(request):
    if request.method == "POST":
        phone = request.POST.get("phone_number")

        otp = LoginOTP.generate_otp()

        LoginOTP.objects.create(
            phone_number=phone,
            otp=otp,
            otp_type="login"
        )

        print("OTP:", otp)  # For testing in terminal

        return JsonResponse({"status": "sent"})

    return JsonResponse({"status": "failed"})

 

from django.http import JsonResponse
from .models import LoginOTP

def verify_otp(request):
    if request.method == "POST":
        phone = request.POST.get("phone_number")
        otp_input = request.POST.get("otp")

        otp_obj = LoginOTP.objects.filter(
            phone_number=phone,
            otp=otp_input,
            otp_type="login",
            is_verified=False
        ).last()

        if otp_obj and not otp_obj.is_expired():
            otp_obj.is_verified = True
            otp_obj.save()
            return JsonResponse({"status": "success"})

    return JsonResponse({"status": "failed"})




@login_required
def order_products(request):

    products = Product.objects.filter(is_active=True).order_by("display_order")

    profile, created = LifeTagProfile.objects.get_or_create(user=request.user)

    if request.method == "POST":

        product_id = request.POST.get("product_id")
        quantity = int(request.POST.get("quantity", 1))

        custom_desc = request.POST.get("custom_description")
        color = request.POST.get("color")
        custom_text = request.POST.get("custom_text")
        logo = request.FILES.get("logo")

        product = Product.objects.get(id=product_id)

        Order.objects.create(
            user=request.user,
            profile=profile,
            product=product,
            quantity=quantity,
            custom_description=custom_desc,
            color=color,
            custom_text=custom_text,
            logo=logo
        )

        messages.success(request, "Order placed successfully.")
        return redirect("order_products")

    return render(request, "order_products.html", {
        "products": products
    })

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "my_orders.html", {"orders": orders})


@login_required
def add_insurance(request):

    profile, created = LifeTagProfile.objects.get_or_create(user=request.user)

    insurance_companies = [
        {
            "name": "Star Health Insurance",
            "desc": "India’s leading standalone health insurer",
            "link": "https://www.starhealth.in/",
        },
        {
            "name": "HDFC ERGO Health Insurance",
            "desc": "Cashless hospitals across India",
            "link": "https://www.hdfcergo.com/",
        },
        {
            "name": "ICICI Lombard Health Insurance",
            "desc": "Digital claims & wide hospital network",
            "link": "https://www.icicilombard.com/",
        },
        {
            "name": "Care Health Insurance",
            "desc": "Popular family floater plans",
            "link": "https://www.careinsurance.com/",
        },
        {
            "name": "Niva Bupa Health Insurance",
            "desc": "Quick claims & premium hospitals",
            "link": "https://www.nivabupa.com/",
        },
    ]

    if request.method == "POST":

        profile.has_insurance = True
        profile.insurance_provider = request.POST.get("provider")
        profile.insurance_policy_number = request.POST.get("policy")

        profile.save()

        return redirect("dashboard")

     
    return render(request, "add_insurance.html", {
        "insurance_companies": insurance_companies
    })


from django.http import JsonResponse

def send_alert(request, token):

    profile = get_object_or_404(LifeTagProfile, token=token)

    lat = request.GET.get("lat")
    lon = request.GET.get("lon")

    contacts = profile.emergency_contacts.all()

    for contact in contacts:

        message = f"""
🚨 ApadMitra Emergency Alert

{profile.name} may be in an emergency.

Blood: {profile.blood_group}

Location:
https://maps.google.com/?q={lat},{lon}
"""

        # TEMP: print instead of SMS
        print(f"Sending to {contact.phone_number}: {message}")

    return JsonResponse({"status": "alert_sent"})


def emergency_short(request, short_id):

    profile = get_object_or_404(LifeTagProfile, short_id=short_id)

    return emergency(request, profile.token)



import requests
from django.conf import settings


def send_sms(phone, message):
    print(f"[SMS BLOCKED DEMO] {phone} -> {message}")

def forgot_password(request):

    step = "phone"
    message = None

    if request.method == "POST":

        step_type = request.POST.get("step")

        # STEP 1: Enter Phone
        if step_type == "phone":

            phone = request.POST.get("phone")

            try:
                profile = LifeTagProfile.objects.get(phone_number=phone)

                otp = LoginOTP.generate_otp()

                LoginOTP.objects.create(
                    phone_number=phone,
                    otp=otp,
                    otp_type="forgot"
                )

                print(f"[FORGOT OTP]: {otp}")

                request.session["reset_phone"] = phone
                step = "otp"

            except LifeTagProfile.DoesNotExist:
                message = "Phone number not registered."

        # STEP 2: Verify OTP
        elif step_type == "otp":

            phone = request.session.get("reset_phone")
            entered_otp = request.POST.get("otp")

            otp_obj = LoginOTP.objects.filter(
                phone_number=phone,
                otp=entered_otp,
                otp_type="forgot",
                is_verified=False
            ).last()

            if otp_obj and not otp_obj.is_expired():
                otp_obj.is_verified = True
                otp_obj.save()
                step = "reset"
            else:
                message = "Invalid OTP"

        # STEP 3: Reset Password
        elif step_type == "reset":

            phone = request.session.get("reset_phone")
            new_password = request.POST.get("password")

            profile = LifeTagProfile.objects.get(phone_number=phone)
            user = profile.user

            user.set_password(new_password)
            user.save()

            request.session.pop("reset_phone", None)

            return redirect("login")

    return render(request, "forgot_password.html", {
        "step": step,
        "message": message
    })



from .forms import MedicalRecordForm
from django.contrib.auth.decorators import login_required


@login_required
def upload_medical_record(request):

    profile = LifeTagProfile.objects.get(
        user=request.user
    )

    if request.method == "POST":

        form = MedicalRecordForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            record = form.save(commit=False)

            record.profile = profile

            record.save()

            return redirect(
                "medical_records"
            )

    else:

        form = MedicalRecordForm()

    return render(
        request,
        "upload_medical_record.html",
        {
            "form": form
        }
    )


@login_required
def medical_records(request):

    profile = LifeTagProfile.objects.get(
        user=request.user
    )

    records = profile.medical_records.order_by(
        "-uploaded_at"
    )

    return render(
        request,
        "medical_records.html",
        {
            "records": records
        }
    )

@login_required
def edit_medical_record(request, record_id):

    profile = LifeTagProfile.objects.get(
        user=request.user
    )

    record = get_object_or_404(
        MedicalRecord,
        id=record_id,
        profile=profile
    )

    if request.method == "POST":

        form = MedicalRecordForm(
            request.POST,
            request.FILES,
            instance=record
        )

        if form.is_valid():

            form.save()

            return redirect(
                "medical_records"
            )

    else:

        form = MedicalRecordForm(
            instance=record
        )

    return render(
        request,
        "edit_medical_record.html",
        {
            "form": form,
            "record": record
        }
    )


@login_required
def delete_medical_record(request, record_id):

    profile = LifeTagProfile.objects.get(
        user=request.user
    )

    record = get_object_or_404(
        MedicalRecord,
        id=record_id,
        profile=profile
    )

    if request.method == "POST":

        record.delete()

        return redirect(
            "medical_records"
        )

    return render(
        request,
        "delete_medical_record.html",
        {
            "record": record
        }
    )


@login_required
def view_medical_record(request, record_id):

    profile = get_object_or_404(
        LifeTagProfile,
        user=request.user
    )

    record = get_object_or_404(
        MedicalRecord,
        id=record_id,
        profile=profile
    )

    file_name = record.uploaded_file.name.lower()

    extension = file_name.split(".")[-1]

    return render(
        request,
        "view_medical_record.html",
        {
            "record": record,
            "extension": extension
        }
    )