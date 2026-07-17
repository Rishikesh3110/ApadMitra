from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
     path("send-otp/", views.send_otp, name="send_otp"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),
    path('e/<uuid:token>/', views.emergency, name='emergency'),

    # Printable card (logged in user)
    path('print-card/', views.printable_card, name='print_card'),
    path("alert/<uuid:token>/", views.send_alert, name="send_alert"),

    path("products/", views.order_products, name="order_products"),
path("orders/", views.my_orders, name="my_orders"),
path('forgot-password/', views.forgot_password, name='forgot_password'),

path("add-insurance/", views.add_insurance, name="add_insurance"),




path(
    "medical-vault/",
    views.medical_records,
    name="medical_records"
),

path(
    "medical-vault/upload/",
    views.upload_medical_record,
    name="upload_medical_record"
),

path(
        "id/<str:short_id>/",
        views.emergency_short,
        name="emergency_short"
    ),


path(
    "medical-vault/edit/<int:record_id>/",
    views.edit_medical_record,
    name="edit_medical_record"
),

path(
    "medical-vault/view/<int:record_id>/",
    views.view_medical_record,
    name="view_medical_record"
),

path(
    "medical-vault/delete/<int:record_id>/",
    views.delete_medical_record,
    name="delete_medical_record"
),



]


from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)