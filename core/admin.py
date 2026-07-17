from django.contrib import admin
from .models import (
    LifeTagProfile,
    EmergencyAccessLog,
    LoginOTP,
    EmergencyContact,
    Product,
    Order
)


# ==============================
# USER PROFILE
# ==============================
@admin.register(LifeTagProfile)
class LifeTagProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "phone_number",
        "blood_group",
        "language",
        "is_active",
        "last_updated"
    )

    list_filter = ("blood_group", "language", "is_active")

    search_fields = (
        "user__username",
        "phone_number",
        "name"
    )

    readonly_fields = ("token", "qr_code", "last_updated")


# ==============================
# EMERGENCY CONTACTS
# ==============================
@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):

    list_display = (
        "profile",
        "name",
        "relation",
        "phone_number",
        "city",
        "priority"
    )

    list_filter = ("city",)

    search_fields = (
        "name",
        "phone_number",
        "profile__user__username"
    )


# ==============================
# ACCESS LOGS
# ==============================
@admin.register(EmergencyAccessLog)
class EmergencyAccessLogAdmin(admin.ModelAdmin):

    list_display = (
        "profile",
        "level_accessed",
        "ip_address",
        "accessed_at"
    )

    list_filter = ("level_accessed",)

    search_fields = (
        "profile__user__username",
        "ip_address"
    )

    readonly_fields = ("accessed_at",)


# ==============================
# OTP LOGS
# ==============================
@admin.register(LoginOTP)
class LoginOTPAdmin(admin.ModelAdmin):

    list_display = (
        "phone_number",
        "otp_type",
        "is_verified",
        "created_at"
    )

    list_filter = ("otp_type", "is_verified")

    search_fields = ("phone_number",)

    readonly_fields = ("created_at",)


# ==============================
# PRODUCTS
# ==============================
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "product_type",
        "base_price",
        "stock",
        "is_active"
    )

    list_filter = (
        "product_type",
        "is_active"
    )

    search_fields = ("name",)


# ==============================
# ORDERS
# ==============================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "product",
        "quantity",
        "status",
        "color",
        "custom_text",
        "created_at"
    )

    readonly_fields = (
        "user",
        "product",
        "quantity",
        "color",
        "custom_text",
        "custom_description",
        "logo",
        "created_at"
    )

    search_fields = ("user__username", "custom_text")

    list_filter = ("status", "product")



from .models import MedicalRecord

admin.site.register(MedicalRecord)