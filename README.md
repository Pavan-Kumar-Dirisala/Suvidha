# 🏛️ Suvidha – Smart Public Grievance Management System

Suvidha is a full-stack web application built using **Django** that digitizes the grievance redressal process for citizens. The platform enables users to register complaints, verify their identity through OTP, upload supporting documents, track complaint status, and allows administrators to efficiently manage, resolve, and analyze grievances through a centralized dashboard.

---

## 🚀 Features

### 👤 Citizen Portal
- Register complaints online
- Email OTP verification
- Upload supporting documents
- Track complaint status
- View complaint history

### 👨‍💼 Admin Portal
- Secure administrator login
- Complaint management dashboard
- Update complaint status
- Add remarks and resolution details
- View complaint analytics
- Complaint history tracking

---

## 🏗️ System Workflow

```text
Citizen
    │
    ▼
Register Complaint
    │
    ▼
OTP Verification
    │
    ▼
Complaint Submitted
    │
    ▼
Admin Dashboard
    │
    ├── Review Complaint
    ├── Update Status
    ├── Add Remarks
    └── Resolve Complaint
    │
    ▼
Citizen Tracks Progress
```

---

## 🛠️ Tech Stack

### Backend
- Python
- Django
- Django ORM

### Database
- SQLite

### Frontend
- HTML5
- CSS3
- JavaScript
- Bootstrap

### Authentication
- Email OTP Verification

### Other
- File Uploads
- Django Templates
- Admin Analytics Dashboard

---

## 📂 Project Structure

```
Suvidha/
│
├── kiosk/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── templates/
│   └── migrations/
│
├── media/
│
├── suvidha/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── manage.py
└── db.sqlite3
```

---

## ⚙️ Installation

### Clone Repository

```bash
git clone https://github.com/Pavan-Kumar-Dirisala/Suvidha.git
cd Suvidha
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

macOS/Linux

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Apply Migrations

```bash
python manage.py migrate
```

### Run Server

```bash
python manage.py runserver
```

Visit

```
http://127.0.0.1:8000/
```

---

## 📸 Screenshots

Add screenshots here.

- Home Page
- Complaint Registration
- OTP Verification
- Citizen Dashboard
- Admin Dashboard
- Analytics Dashboard

---

## 🌟 Key Highlights

- Full-stack Django application
- OTP-based complaint verification
- Role-based administration
- Complaint lifecycle management
- Document upload support
- Interactive analytics dashboard
- Responsive user interface

---

## 🔮 Future Improvements

- Django REST Framework APIs
- JWT Authentication
- PostgreSQL
- Docker Support
- Email Notifications
- SMS OTP
- Complaint Priority Prediction using Machine Learning
- Government Service Integration

---

## 👨‍💻 Author

**Pavan Kumar Dirisala**

- GitHub: https://github.com/Pavan-Kumar-Dirisala
- Portfolio: https://pavan-kumar-dirisala.github.io/Portfolio/

---