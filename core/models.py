import uuid
import random
from datetime import timedelta
from io import BytesIO

import qrcode
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.files import File

import string
import random

def generate_short_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))


# ======================================================
# LIFE TAG PROFILE
# ======================================================

class LifeTagProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    profile_photo = models.ImageField(
        upload_to='profile_photos/',
        blank=True,
        null=True
    )



    # PHONE (PRIMARY LOGIN FIELD)
    phone_number = models.CharField(max_length=15, unique=True)

    short_id = models.CharField(max_length=6, unique=True, blank=True, null=True)

    # BASIC INFO
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(null=True, blank=True)

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-')
    ]

    blood_group = models.CharField(
    max_length=3,
    choices=BLOOD_GROUP_CHOICES,
    blank=True,
    null=True
)

    # MEDICAL INFO
    medical_conditions = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    medications = models.TextField(blank=True, null=True)

    special_notes = models.TextField(blank=True, null=True)
    treating_doctor = models.CharField(max_length=150, blank=True, null=True)
    hospital_name = models.CharField(max_length=150, blank=True, null=True)

    has_insurance = models.BooleanField(default=False)
    insurance_provider = models.CharField(max_length=100, blank=True, null=True)
    insurance_policy_number = models.CharField(max_length=100, blank=True, null=True)
    insurance_phone = models.CharField(max_length=20, blank=True, null=True)

    # PRIMARY EMERGENCY CONTACT
    emergency_contact_name = models.CharField(max_length=100,blank=True,null=True)
    emergency_contact_relation = models.CharField(max_length=50,blank=True,null=True)
    emergency_contact_phone = models.CharField(max_length=15,blank=True,null=True)

    emergency_pin = models.CharField(max_length=4, blank=True, null=True)
    pin_attempts = models.IntegerField(default=0)

    # LANGUAGE
    LANGUAGE_CHOICES = [
        ('en', 'English'),
        ('te', 'Telugu'),
        ('hi', 'Hindi'),
    ]

    language = models.CharField(max_length=5, choices=LANGUAGE_CHOICES, default='en')

    # SECURITY
    token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    is_active = models.BooleanField(default=True)

    # QR + META
    qr_code = models.ImageField(upload_to='qrcodes/', blank=True, null=True)
    last_updated = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):

        # Delete old profile photo if new one uploaded
        if self.pk:
            try:
                old = LifeTagProfile.objects.get(pk=self.pk)

                if old.profile_photo and old.profile_photo != self.profile_photo:
                    old.profile_photo.delete(save=False)

            except LifeTagProfile.DoesNotExist:
                pass

        # Ensure token exists
        if not self.token:
            self.token = uuid.uuid4()

        super().save(*args, **kwargs)

        # Generate QR if not exists
        if not self.qr_code:

            qr_data = f"/e/{self.token}/"

            qr = qrcode.make(qr_data)

            buffer = BytesIO()
            qr.save(buffer, format="PNG")

            filename = f"qr_{self.token}.png"

            self.qr_code.save(filename, File(buffer), save=False)

            super().save(update_fields=["qr_code"])

    def __str__(self):
        return self.phone_number

    @property
    def risk_level(self):
        combined = f"{self.medical_conditions} {self.allergies}".lower()
        keywords = ["diabetes", "asthma", "heart", "allergy", "epilepsy"]
        count = sum(word in combined for word in keywords)

        if count >= 2:
            return "High"
        elif count == 1:
            return "Medium"
        return "Low"

    @property
    def total_scans(self):
        return self.access_logs.count()

# ======================================================
# EMERGENCY ACCESS LOG
# ======================================================

class EmergencyAccessLog(models.Model):
    profile = models.ForeignKey(
        LifeTagProfile,
        on_delete=models.CASCADE,
        related_name='access_logs'
    )

    LEVEL_CHOICES = [
        ('L1', 'Level 1'),
        ('L2', 'Level 2'),
    ]

    level_accessed = models.CharField(max_length=2, choices=LEVEL_CHOICES)
    accessed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    location = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )
    accessed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.profile.phone_number} - {self.level_accessed}"


# ======================================================
# LOGIN OTP
# ======================================================

class LoginOTP(models.Model):

    OTP_TYPE_CHOICES = [
        ('login', 'Login'),
        ('emergency', 'Emergency'),
    ]

    phone_number = models.CharField(max_length=15)
    otp = models.CharField(max_length=6)
    otp_type = models.CharField(max_length=20, choices=OTP_TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    @staticmethod
    def generate_otp():
        return f"{random.randint(0, 999999):06d}"

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=5)

    def __str__(self):
        return f"{self.phone_number} - {self.otp_type}"


# ======================================================
# ADDITIONAL EMERGENCY CONTACTS
# ======================================================

class EmergencyContact(models.Model):
    profile = models.ForeignKey(
        LifeTagProfile,
        on_delete=models.CASCADE,
        related_name="emergency_contacts"
    )

    name = models.CharField(max_length=100)
    relation = models.CharField(max_length=50)
    phone_number = models.CharField(max_length=15)

    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    pincode = models.CharField(max_length=10, blank=True, null=True)

    priority = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.name} ({self.city})"


# ======================================================
# PRODUCT MODEL
# ======================================================

class Product(models.Model):

    PRODUCT_TYPES = [
        ("sticker", "Helmet Sticker"),
        ("bracelet", "Medical Bracelet"),
        ("tag", "Key Tag"),
        ("card", "ID Card"),
        ("custom", "Custom Order"),
    ]

    name = models.CharField(max_length=100)
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES)

    description = models.TextField(blank=True, null=True)

    base_price = models.DecimalField(max_digits=8, decimal_places=2)

    image = models.ImageField(upload_to="products/", blank=True, null=True)

    stock = models.PositiveIntegerField(default=100)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    display_order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.name} (₹{self.base_price})"

# ======================================================
# ORDER MODEL
# ======================================================
class Order(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("completed", "Completed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    profile = models.ForeignKey(LifeTagProfile, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)

    custom_text = models.CharField(max_length=100, blank=True, null=True)
    color = models.CharField(max_length=50, blank=True, null=True)
    logo = models.ImageField(upload_to="custom_logos/", blank=True, null=True)
    custom_description = models.TextField(blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product}"



# ---------------------------
# INSURANCE
# ---------------------------

has_insurance = models.BooleanField(default=False)

insurance_provider = models.CharField(
    max_length=100,
    blank=True,
    null=True
)

insurance_policy_number = models.CharField(
    max_length=100,
    blank=True,
    null=True
)



profile_photo = models.ImageField(
    upload_to="profile_photos/",
    blank=True,
    null=True
)


from django.db import models


class MedicalRecord(models.Model):

    RECORD_TYPES = [
        ("prescription", "Prescription"),
        ("lab_report", "Lab Report"),
        ("blood_test", "Blood Test"),
        ("scan", "Scan"),
        ("xray", "X-Ray"),
        ("mri", "MRI"),
        ("ct_scan", "CT Scan"),
        ("discharge", "Discharge Summary"),
        ("insurance", "Insurance"),
        ("other", "Other"),
    ]

    STATUS_CHOICES = [
        ("self", "Self Reported"),
        ("verified", "Verified"),
    ]

    profile = models.ForeignKey(
        "LifeTagProfile",
        on_delete=models.CASCADE,
        related_name="medical_records"
    )

    title = models.CharField(max_length=255)

    record_type = models.CharField(
        max_length=30,
        choices=RECORD_TYPES
    )

    hospital_name = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    record_date = models.DateField(
        blank=True,
        null=True
    )

    uploaded_file = models.FileField(
        upload_to="medical_records/"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="self"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
    auto_now=True
)

    def __str__(self):
        return f"{self.title} - {self.profile.name}"