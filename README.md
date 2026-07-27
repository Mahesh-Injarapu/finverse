# 💰 FINVERSE 3D – Personal Finance Intelligence System

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite)
![Three.js](https://img.shields.io/badge/Three.js-WebGL-black?style=for-the-badge&logo=three.js)
![Chart.js](https://img.shields.io/badge/Chart.js-Analytics-FF6384?style=for-the-badge)
![Pytest](https://img.shields.io/badge/PyTest-11%20Tests%20Passed-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

</p>

---

## 🌟 Project Overview

**FINVERSE 3D** is a modern Personal Finance Intelligence System developed using **Python**, **Flask**, and **SQLite**. The application enables users to securely manage their financial activities through an intuitive web interface while providing meaningful insights into spending habits, budget utilization, savings progress, and overall financial health.

Designed with a modular **Service-Layer Architecture**, the system follows software engineering best practices to ensure maintainability, scalability, and clean separation of concerns. The project combines a futuristic **Glassmorphism UI**, an interactive **Three.js 3D landing page**, and dynamic **Chart.js analytics** to deliver an engaging user experience.

In addition to the web application, FINVERSE 3D also provides a standalone Interactive Command-Line Interface (CLI), allowing users to perform core financial operations using the same shared SQLite database and business logic.

---

# 🎯 Project Objectives

The primary objectives of this project are:

- Build a secure personal finance management system.
- Track daily income and expenses efficiently.
- Help users manage monthly budgets.
- Monitor long-term savings goals.
- Generate meaningful financial reports.
- Improve financial awareness through intelligent insights.
- Demonstrate modern Full Stack Flask development practices.
- Showcase clean software architecture for internship evaluation.

---

# ✨ Key Features

## 🔐 Authentication & User Management

- Secure User Registration
- Login & Logout System
- Password Hashing using Werkzeug
- Session Management
- Profile Management
- Input Validation
- Protected Routes

---

## 💰 Transaction Management

- Add Income
- Add Expenses
- Edit Transactions
- Delete Transactions
- Transaction Search
- Category Filtering
- Sorting
- Pagination

---

## 📊 Interactive Dashboard

- Financial Overview
- Income vs Expense Summary
- Monthly Statistics
- Recent Transactions
- Financial Health Score
- Interactive Charts
- Quick Navigation

---

## 🎯 Budget Management

- Create Category Budgets
- Budget Progress Tracking
- Spending Alerts
- Safe / Warning / Critical Status
- Budget Utilization Percentage

---

## 🏆 Savings Goals

- Create Savings Goals
- Add Contributions
- Progress Tracking
- Remaining Amount
- Days Remaining
- Completion Percentage

---

## 📈 Reports & Analytics

- Monthly Reports
- Yearly Reports
- Income Analysis
- Expense Analysis
- Financial Health Score
- CSV Export
- Interactive Charts

---

## 🤖 Smart Financial Insights

- Rule-Based Recommendations
- Spending Pattern Analysis
- Budget Suggestions
- Savings Recommendations
- Financial Improvement Tips

---

## 💾 Backup & Restore

- One-Click Database Backup
- Timestamped Backup Files
- Safe Database Restore
- Automatic Recovery Checkpoints

---

## 🎨 Modern User Interface

- Glassmorphism Design
- Fully Responsive Layout
- Mobile Friendly
- Three.js Interactive Hero
- Chart.js Analytics
- Smooth Animations
- Dark Theme

---

# 🏗️ System Architecture

```text
                        User
                          │
                  Web Browser / CLI
                          │
                  Flask Application
                          │
        ┌────────────────────────────────┐
        │           Route Layer          │
        └────────────────────────────────┘
                          │
        ┌────────────────────────────────┐
        │         Service Layer          │
        │ Authentication Service         │
        │ Transaction Service            │
        │ Budget Service                 │
        │ Report Service                 │
        │ Insights Service               │
        │ Backup Service                 │
        └────────────────────────────────┘
                          │
        ┌────────────────────────────────┐
        │          Model Layer           │
        └────────────────────────────────┘
                          │
                   SQLite Database
```

---

# 🛠️ Technology Stack

| Layer | Technologies | Purpose |
|:------|:-------------|:--------|
| **Programming Language** | Python 3.11+ | Backend Development |
| **Framework** | Flask 3.0 | Web Application Framework |
| **Template Engine** | Jinja2 | Dynamic HTML Rendering |
| **Database** | SQLite3 | Persistent Data Storage |
| **Frontend** | HTML5, CSS3, JavaScript | User Interface |
| **UI Design** | Glassmorphism | Modern User Experience |
| **3D Graphics** | Three.js | Interactive Landing Page |
| **Charts** | Chart.js | Financial Analytics |
| **Authentication** | Werkzeug Security | Password Hashing & Login |
| **Forms** | Flask-WTF | Form Validation & CSRF Protection |
| **Testing** | PyTest | Unit Testing |

---
# 📁 Project Directory Structure

```text
FinVerse3D/
│
├── app.py                      # Flask Application Entrypoint & Factory
├── cli.py                      # Interactive Command Line Application
├── config.py                   # Environment & Configuration Loader
├── requirements.txt            # Python Dependencies
├── README.md                   # Project Documentation
├── .env.example                # Environment Variable Template
├── .gitignore                  # Git Ignore Rules
│
├── database/
│   ├── __init__.py
│   ├── finance.db              # SQLite Database (Auto Generated)
│   ├── schema.sql              # Database Schema
│   └── database.py             # Database Connection Helper
│
├── models/
│   ├── __init__.py
│   ├── user.py
│   ├── transaction.py
│   ├── budget.py
│   └── savings_goal.py
│
├── services/
│   ├── __init__.py
│   ├── auth_service.py
│   ├── transaction_service.py
│   ├── budget_service.py
│   ├── report_service.py
│   ├── insights_service.py
│   └── backup_service.py
│
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py
│   ├── dashboard_routes.py
│   ├── transaction_routes.py
│   ├── budget_routes.py
│   └── report_routes.py
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── transactions.html
│   ├── budgets.html
│   ├── goals.html
│   ├── reports.html
│   ├── profile.html
│   ├── 404.html
│   └── 500.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── assets/
│
├── backups/
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_transactions.py
│   ├── test_budget.py
│   └── test_reports.py
│
└── documentation/
    ├── API_REFERENCE.md
    ├── DATABASE_DESIGN.md
    ├── PROJECT_REPORT.md
    ├── USER_MANUAL.md
    ├── test_results.txt
    └── screenshots/
```

---

# 🧩 Application Modules

The application is organized into multiple independent modules following a Service-Layer Architecture.

| Module | Description |
|:-------|:------------|
| 🔐 Authentication | User registration, login, logout, session handling, and profile management. |
| 📊 Dashboard | Displays financial overview, summaries, analytics, and recent activities. |
| 💰 Transactions | Create, update, delete, search, filter, and organize income and expenses. |
| 🎯 Budgets | Manage monthly category budgets and monitor spending progress. |
| 🏆 Savings Goals | Create financial goals, add contributions, and monitor progress. |
| 📈 Reports | Generate monthly and yearly financial reports with visual analytics. |
| 🤖 Insights | Provides smart financial suggestions based on user spending patterns. |
| 💾 Backup & Restore | Create secure database backups and restore previous versions safely. |

---

# 📸 Application Screenshots

The project includes screenshots demonstrating the major functionalities of the application.

| Module | Screenshot |
|:-------|:-----------|
| 🏠 Home | `documentation/screenshots/Home.png` |
| 🔐 Login | `documentation/screenshots/Login.png` |
| 📝 Register | `documentation/screenshots/Register.png` |
| 📊 Dashboard | `documentation/screenshots/Dashboard.png` |
| 💰 Transactions | `documentation/screenshots/Transactions.png` |
| 🎯 Budgets | `documentation/screenshots/Budgets.png` |
| 🏆 Savings Goals | `documentation/screenshots/Savings_Goals.png` |
| 📈 Reports | `documentation/screenshots/Reports.png` |
| ⚙️ Profile & Backup | `documentation/screenshots/Profile_Backup.png` |

> **Note:** These screenshots provide a visual walkthrough of the application's primary features and user interface.

---

# 🚀 Quick Start Guide

## Prerequisites

Before running the application, ensure the following software is installed:

- Python 3.11 or later
- Git (Optional)
- Modern Web Browser (Chrome, Edge, Firefox)

---

## 1️⃣ Clone the Repository

```bash
git clone <repository-url>
cd FinVerse3D
```

Or open the existing project directory.

---

## 2️⃣ Create Virtual Environment

```bash
python -m venv venv
```

---

## 3️⃣ Activate Virtual Environment

### Windows

```powershell
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

---

## 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 5️⃣ Configure Environment

Create the environment configuration file.

```bash
copy .env.example .env
```

Edit the `.env` file if additional configuration is required.

---

## 6️⃣ Run the Web Application

```bash
python app.py
```

The application automatically:

- Creates the SQLite database (if it does not exist)
- Initializes all required tables
- Starts the Flask development server

Open your browser and navigate to:

```text
http://127.0.0.1:5000
```

---

## 7️⃣ Launch the Interactive CLI

Open a second terminal with the virtual environment activated.

```bash
python cli.py
```

The CLI shares the same business logic and SQLite database as the web application.

---

## 8️⃣ Execute Unit Tests

```bash
pytest -v
```

The tests execute using an isolated testing database without modifying production data.

# 🔒 Security Features

Security has been an important consideration throughout the development of FINVERSE 3D. The application implements multiple security mechanisms to protect user information and maintain data integrity.

| Security Feature | Description |
|:-----------------|:------------|
| 🔐 Password Hashing | Passwords are securely hashed using Werkzeug Security before storage. |
| 🛡️ Session Management | Authenticated user sessions are securely maintained using Flask sessions. |
| 🚫 SQL Injection Prevention | All database queries use parameterized SQL statements. |
| 📝 Input Validation | User inputs are validated on both client and server sides. |
| 🛡️ CSRF Protection | Flask-WTF provides CSRF tokens for secure form submissions. |
| 💾 Secure Backup Handling | Backup and restore operations are restricted to authorized users. |
| 📂 Path Validation | Backup restore paths are validated to prevent path traversal attacks. |

---

# 🧪 Testing

The project has been thoroughly tested using **PyTest** to ensure application reliability and correctness.

## Test Coverage

- ✅ User Authentication
- ✅ Transaction Management
- ✅ Budget Management
- ✅ Financial Reports
- ✅ Health Score Calculations
- ✅ Route Validation
- ✅ Database Operations

### Test Result

```text
==============================
11 Tests Passed
0 Tests Failed
==============================
```

The complete test output is available in:

```
documentation/test_results.txt
```

---

# 📚 Documentation

Comprehensive project documentation has been prepared to support users, developers, and evaluators.

| Document | Purpose |
|:---------|:--------|
| 📘 USER_MANUAL.md | End-user guide for operating the application |
| 🗄️ DATABASE_DESIGN.md | Database schema, ER diagrams, and relationships |
| 🔗 API_REFERENCE.md | Route and endpoint documentation |
| 📄 PROJECT_REPORT.md | Complete internship project report |
| 📸 Screenshots | Application interface preview |
| 🧪 test_results.txt | PyTest execution results |

---

# ⭐ Project Highlights

✔ Service Layer Architecture

✔ Flask Blueprints

✔ SQLite Database Integration

✔ Secure Authentication System

✔ Responsive Glassmorphism User Interface

✔ Interactive Three.js Landing Page

✔ Chart.js Financial Analytics

✔ Complete CRUD Operations

✔ Budget Management System

✔ Savings Goal Tracking

✔ Financial Health Score

✔ Smart Financial Insights

✔ CSV Report Export

✔ Database Backup & Restore

✔ Unit Testing with PyTest

✔ Comprehensive Documentation

---

# 🎓 Learning Outcomes

This project demonstrates practical experience in:

- Python Programming
- Flask Web Development
- SQLite Database Design
- Service Layer Architecture
- Authentication & Authorization
- CRUD Operations
- Jinja2 Template Engine
- Frontend Development (HTML, CSS, JavaScript)
- Three.js Integration
- Chart.js Visualization
- Responsive Web Design
- Unit Testing using PyTest
- Software Documentation
- Version Control using Git & GitHub

---

# 📊 Project Statistics

| Metric | Status |
|:-------|:------:|
| Python Version | ✅ 3.11+ |
| Framework | ✅ Flask 3.x |
| Database | ✅ SQLite3 |
| Frontend | ✅ HTML5, CSS3, JavaScript |
| Charts | ✅ Chart.js |
| 3D Graphics | ✅ Three.js |
| Testing Framework | ✅ PyTest |
| Unit Tests | ✅ 11 Passed |
| Documentation | ✅ Complete |

---

# 🚀 Future Enhancements

The following features can be incorporated in future versions of the application:

- 🤖 AI-powered Expense Prediction
- 📱 Mobile Application Support
- ☁️ Cloud Data Synchronization
- 📧 Email Notifications
- 📷 OCR Bill & Receipt Scanner
- 🌍 Multi-Currency Support
- 🎤 Voice-Based Expense Entry
- 📊 Advanced Financial Forecasting
- 🔔 Smart Budget Notifications
- 📈 Investment Portfolio Tracking

---

# 👨‍💻 Developer

**Mahesh Injarapu**

**Web Developer | Python Developer | AI Enthusiast**

This project was developed as part of an internship to demonstrate practical knowledge of modern full-stack web development using Flask, SQLite, and contemporary frontend technologies while following clean software engineering principles.

---

# 🙏 Acknowledgements

Special thanks to:

- Flask Community
- Python Software Foundation
- Three.js
- Chart.js
- SQLite
- PyTest
- Open Source Community

for providing the tools and resources that made this project possible.

---

# 📄 License

This project is licensed under the **MIT License**.

You are free to use, modify, and distribute this project for educational and learning purposes while retaining proper attribution.

---

<div align="center">

## ⭐ If you found this project useful, consider giving it a star!

**Made with ❤️ using Python, Flask, SQLite, Three.js & Chart.js**

</div>