# CAMPORA – AI-Powered College Grievance Management System

**CAMPORA by INFERA** is an intelligent college grievance management platform designed to simplify complaint submission, automate department routing, predict complaint priority, and improve transparency in grievance resolution.

## 🎯 Project Overview

CAMPORA helps students and college administrators manage grievances through a centralized digital platform. It aims to ensure that every complaint reaches the appropriate department and can be tracked until resolution.

## ✨ Key Features

- **Student Grievance Submission** – Submit complaints through a structured interface.
- **AI-Based Priority Prediction** – Identify and prioritize grievances based on urgency.
- **Automatic Department Routing** – Route complaints to the appropriate department.
- **Role-Based Dashboards** – Separate dashboards for Students, Staff, and Super Admin.
- **Complaint Tracking** – Monitor complaint status and resolution progress.
- **Document Upload** – Attach supporting evidence to complaints.
- **Email Notifications** – Keep users informed about complaint updates.
- **Secure Authentication** – Controlled access and account verification.

## 👥 User Roles

| Role | Responsibilities |
|---|---|
| Student | Submit and track grievances |
| Staff | View and manage assigned department grievances |
| Super Admin | Manage users, departments, and overall grievances |

## 🛠️ Technologies Used

- Python
- Django
- HTML
- CSS
- JavaScript
- AI / Machine Learning

## 📂 Project Structure

```text
College-Grievance/
│
├── college_grievance/
├── grievances/
├── templates/
├── manage.py
├── populate_sample_data.py
├── seed_data.py
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/gowtham151028/College-Grievance.git
```

### 2. Navigate to the project

```bash
cd College-Grievance
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Run the development server

```bash
python manage.py runserver
```

Open your browser:

`http://127.0.0.1:8000/`

## 🔐 Security

- Role-based access control.
- Protected authentication.
- Secure handling of user information.
- Environment-based configuration for sensitive credentials.

## 🚀 Project Vision

Our vision is to create a smarter, more transparent, and efficient college grievance management ecosystem where every student's voice matters.

## 👨‍💻 Developed By

**INFERA Team**

Project Name: CAMPORA  
Category: Artificial Intelligence & Web Development  
Repository: [College-Grievance](https://github.com/gowtham151028/College-Grievance)

---

**CAMPORA = Campus + INFERA**

*Your Campus. Your Voice. Our Responsibility.*
