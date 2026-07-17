from django import forms
from django.contrib.auth.models import User
from .models import LifeTagProfile


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Create Password (min 6 characters)"
        }),
        min_length=6
    )

    class Meta:
        model = User
        fields = ['username', 'password']
        widgets = {
            'username': forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Choose Username"
            }),
        }

class BasicProfileForm(forms.ModelForm):

    class Meta:
        model = LifeTagProfile

        fields = [
            "phone_number",
            "name",
        ]

        widgets = {

            "phone_number": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "10-digit Mobile Number",
                "pattern": "[0-9]{10}",
                "maxlength": "10"
            }),

            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Full Name"
            }),

        }


class ProfileForm(forms.ModelForm):

    # 🔥 ADD THIS FIELD
    emergency_pin = forms.CharField(
        max_length=4,
        required=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Enter 4-digit Security PIN"
        })
    )

    class Meta:
        model = LifeTagProfile
        fields = [
            'phone_number',
            'name',
            'age',
            'blood_group',
            'medical_conditions',
            'allergies',
            'medications',
            'special_notes',
            'treating_doctor',
            'hospital_name',
            'language',
            'emergency_pin'   # 🔥 ADD THIS
        ]

        widgets = {

            'phone_number': forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "10-digit Mobile Number",
                "pattern": "[0-9]{10}",
                "maxlength": "10",
                "required": True
            }),

            'name': forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Full Name",
                "required": True
            }),

            'age': forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Age",
                "min": 1,
                "max": 120,
                "required": True
            }),

            'blood_group': forms.Select(attrs={
                "class": "form-select",
                "required": True
            }),

            'medical_conditions': forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2,
                "placeholder": "Diabetes, Heart disease, etc."
            }),

            'allergies': forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2,
                "placeholder": "Drug / Food allergies"
            }),

            'medications': forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2,
                "placeholder": "Current medications"
            }),

            'special_notes': forms.Textarea(attrs={
                "class": "form-control",
                "rows": 2,
                "placeholder": "Important medical notes"
            }),

            'treating_doctor': forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Doctor Name"
            }),

            'hospital_name': forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Hospital Name"
            }),

            'language': forms.Select(attrs={
                "class": "form-select"
            }),
        }

    # 🔥 ADD VALIDATION
    def clean_emergency_pin(self):
        pin = self.cleaned_data.get("emergency_pin")

        if pin:
            if not pin.isdigit():
                raise forms.ValidationError("PIN must be numeric")
            if len(pin) != 4:
                raise forms.ValidationError("PIN must be exactly 4 digits")

        return pin





from django import forms
from .models import MedicalRecord


class MedicalRecordForm(forms.ModelForm):

    class Meta:
        model = MedicalRecord

        fields = [
            "title",
            "record_type",
            "hospital_name",
            "record_date",
            "uploaded_file"
        ]

        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "record_type": forms.Select(attrs={
                "class": "form-select"
            }),

            "hospital_name": forms.TextInput(attrs={
                "class": "form-control"
            }),

            "record_date": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date"
            }),

            "uploaded_file": forms.FileInput(attrs={
                "class": "form-control"
            }),
        }