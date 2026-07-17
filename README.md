# 🚑 ApadMitra - Emergency Medical QR Identification System

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python">
  <img src="https://img.shields.io/badge/Django-Framework-green?style=for-the-badge&logo=django">
  <img src="https://img.shields.io/badge/SQLite-Database-blue?style=for-the-badge&logo=sqlite">
  <img src="https://img.shields.io/badge/Bootstrap-Frontend-purple?style=for-the-badge&logo=bootstrap">
  <img src="https://img.shields.io/badge/Status-Prototype-success?style=for-the-badge">
</p>

---

## 📌 Overview

**ApadMitra** is a smart emergency medical identification platform designed to help first responders, hospitals, and citizens access life-saving medical information during emergencies.

The platform generates a unique QR code for every registered user. When the QR code is scanned during an emergency, essential medical information becomes instantly available, while sensitive medical details remain protected through OTP-based verification from the user's emergency contact.

ApadMitra bridges the communication gap between unconscious patients and emergency responders, enabling faster and safer medical decisions while preserving user privacy.

---

# 🚨 Problem Statement

During road accidents and medical emergencies, victims are often unconscious or unable to communicate.

This results in:

- Unknown blood group
- Unknown allergies
- Unknown medical history
- Delay in treatment
- Difficulty contacting family members
- Increased medical risk

Existing medical records are not easily accessible during emergencies.

ApadMitra solves this problem using a secure QR-based emergency identification system.

---

# 💡 Solution

ApadMitra provides every user with a unique Emergency Medical QR Code.

When scanned:

- Basic emergency information is displayed instantly.
- Sensitive medical information is protected.
- OTP verification is sent to the registered emergency contact.
- Only after successful verification are detailed medical records displayed.

This ensures both:

- Immediate emergency assistance
- User privacy and consent

---

# ✨ Key Features

## 👤 User Management

- User Registration
- Secure Login
- Personal Medical Profile
- Emergency Contact Management

---

## 📱 QR Medical Identity

- Unique QR Code generation
- Downloadable Emergency QR
- QR linked to individual profile
- Easy scanning during emergencies

---

## 🔒 Two-Level Secure Access

### Level 1 (Instant Access)

Visible immediately after QR scan:

- Name
- Age
- Blood Group
- Emergency Contact
- Critical Medical Alerts

---

### Level 2 (Protected Access)

Accessible only after OTP verification.

Includes:

- Complete Medical History
- Allergies
- Medications
- Chronic Diseases
- Insurance Information
- Additional Medical Details

---

## 📩 OTP Verification

- Secure OTP Generation
- Emergency Contact Authentication
- Controlled access to sensitive medical information
- Privacy-first design

---

## 📊 User Dashboard

- View Medical Profile
- Update Personal Information
- Manage Emergency Contacts
- Download QR Code
- Scan Activity Monitoring

---

## 🛡 Security Features

- OTP-based Authentication
- Controlled Medical Data Access
- Privacy Protection
- Secure QR Identification

---

# 🏗 System Workflow

```
User Registration
        │
        ▼
Medical Profile Creation
        │
        ▼
QR Code Generation
        │
        ▼
Emergency QR Scan
        │
        ▼
Basic Details Displayed
        │
        ▼
OTP Sent to Emergency Contact
        │
        ▼
OTP Verification
        │
        ▼
Complete Medical Information Access
```

---

# 🛠 Technology Stack

## Backend

- Python
- Django

## Frontend

- HTML
- CSS
- Bootstrap
- JavaScript

## Database

- SQLite

## Other Libraries

- QR Code Generator
- Django Authentication
- OTP Verification
- Static Media Handling

---

# 📂 Project Structure

```
ApadMitra/

│── core/
│── lifetag/
│── media/
│── static/
│── templates/
│── manage.py
│── requirements.txt
│── db.sqlite3
```

> **Note:** The internal Django project folder is named `lifetag`. The product branding and application name are **ApadMitra**.

---

# ⚙ Installation

## Clone Repository

```bash
git clone https://github.com/rishikesh_ganta/ApadMitra.git
```

## Navigate

```bash
cd ApadMitra
```

## Create Virtual Environment

```bash
python -m venv venv
```

## Activate Virtual Environment

Windows

```bash
venv\Scripts\activate
```

Linux / Mac

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Server

```bash
python manage.py runserver
```

Open:

```
http://127.0.0.1:8000/
```

---

# 📸 Application Modules

- Home Page
- User Registration
- Login
- Dashboard
- Emergency Profile
- QR Generation
- QR Scanner
- OTP Verification
- Medical Information
- Emergency Contacts

---

# 🎯 Target Users

- Students
- Families
- Senior Citizens
- Accident Victims
- Hospitals
- Ambulance Services
- First Responders
- Individuals with Chronic Diseases

---

# 🌍 Real-World Impact

ApadMitra aims to:

- Reduce emergency response time
- Improve patient safety
- Enable informed medical decisions
- Protect sensitive medical data
- Save lives through faster information access

---

# 🚀 Future Enhancements

- Mobile Application
- NFC Medical Cards
- Smartwatch Integration
- Hospital Integration
- Ambulance Integration
- AI-powered Emergency Assistance
- Multilingual Support
- Cloud Database
- Aadhaar Verification
- Digital Health Record Integration

---

# 🤝 Team

**Project Name**

ApadMitra

Developed as an emergency healthcare solution focused on improving emergency medical response through secure QR-based medical identification.

---

# 📄 License

This project has been developed for educational, research, and hackathon purposes.

---

# ❤️ Acknowledgements

Special thanks to the hackathon organizers, mentors, and everyone who contributed ideas and feedback during the development of ApadMitra.

---

## ⭐ If you like this project, don't forget to give it a Star!
