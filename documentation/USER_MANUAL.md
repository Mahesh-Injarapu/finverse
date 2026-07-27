# FINVERSE 3D – USER MANUAL

## 📖 Table of Contents
1. [Introduction](#introduction)
2. [Installation & Setup](#installation--setup)
3. [User Registration & Authentication](#user-registration--authentication)
4. [Managing Transactions](#managing-transactions)
5. [Monthly Category Budgets](#monthly-category-budgets)
6. [Savings Goals Tracker](#savings-goals-tracker)
7. [Financial Reports & CSV Export](#financial-reports--csv-export)
8. [Database Backup & Restore](#database-backup--restore)
9. [Command-Line Interface (CLI) Usage](#command-line-interface-cli-usage)
10. [Troubleshooting & Support](#troubleshooting--support)

---

## 1. Introduction
FINVERSE 3D is a personal finance management software designed to give users complete control over their money. It offers real-time analytics, automated budget alerts, financial health scoring, and savings tracking across both a Web Application and an interactive Command Line Interface (CLI).

---

## 2. Installation & Setup

### Prerequisites
- Windows 10/11 operating system
- Python 3.11 or later

### Step-by-Step Installation
1. Open PowerShell or Command Prompt.
2. Navigate to the project root directory:
   ```powershell
   cd "d:\projects\finance project"
   ```
3. Create and activate a Python virtual environment:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install required packages:
   ```powershell
   pip install -r requirements.txt
   ```
5. Copy environment setup:
   ```powershell
   copy .env.example .env
   ```
6. Start the web application:
   ```powershell
   python app.py
   ```
7. Access the application in your browser at `http://127.0.0.1:5000`.

---

## 3. User Registration & Authentication

### Registering a New Account
- Click **Start Managing** or navigate to `/register`.
- Fill in your Full Name, Username (3–30 characters), Email, and Password.
- Password Requirements: Minimum 8 characters, containing at least one uppercase letter, one lowercase letter, one number, and one special character (e.g., `@`, `#`, `!`).
- Select your default preferred currency (Default: `INR ₹`).

### Logging In
- Navigate to `/login`.
- Enter your registered Username or Email along with your Password.
- Click **Sign In**.

---

## 4. Managing Transactions

### Adding Transactions
- Go to **Transactions** (`/transactions`).
- Select transaction type: `Income (+)` or `Expense (-)`.
- Enter the Amount in Rupees (₹).
- Select a Category (e.g., *Salary*, *Food*, *Rent*, *Shopping*).
- Select Payment Method (*Cash*, *UPI*, *Debit Card*, *Credit Card*, *Bank Transfer*).
- Enter the Transaction Date and an optional Description.
- Click **Add Transaction**.

### Searching & Filtering
- Use the search bar to filter by keywords in description or category.
- Filter by Type (Income vs Expense) or sort by *Newest*, *Oldest*, *Highest Amount*, or *Lowest Amount*.

---

## 5. Monthly Category Budgets

### Setting a Budget
- Navigate to **Budgets** (`/budgets`).
- Select the Target Month and Year.
- Select an Expense Category and set your maximum spending limit in Rupees.
- Click **Create Budget**.

### Budget Status Badges
- **0% – 69%:** `Safe` (Green badge)
- **70% – 89%:** `Warning` (Yellow badge)
- **90% – 99%:** `Critical` (Orange badge)
- **100%+:** `Exceeded` (Red badge with calculated over-budget amount)

---

## 6. Savings Goals Tracker

### Setting Goals
- Navigate to **Savings Goals** (`/goals`).
- Enter Goal Name (e.g., *Emergency Fund*), Target Amount, and optional Target Date.

### Contributing Money
- Click **Add Savings** on any active goal card.
- Enter contribution amount. When saved amount equals or exceeds the target, the goal status automatically updates to `Completed 🎉`.

---

## 7. Financial Reports & CSV Export

### Reports Overview
- Go to **Reports** (`/reports`).
- Switch between **Monthly** and **Yearly** views.
- View category breakdown doughnut charts, monthly trend lines, average spending, and best savings months.

### CSV Export
- Click **Export CSV** on either the Transactions or Reports page to download a timestamped `.csv` file containing your filtered transaction history.

---

## 8. Database Backup & Restore

### Creating Backups
- Go to **Profile & Backup** (`/profile`).
- Click **Create Backup** to generate a timestamped file (e.g., `finance_backup_2026-07-24_143000.db`).

### Restoring Backups
- Find the desired backup in the **Database Backups** list.
- Click **Restore** and confirm. A pre-restore safety checkpoint is created automatically before overwriting data.

---

## 9. Command-Line Interface (CLI) Usage

### Running the CLI
Run the following in terminal:
```powershell
python cli.py
```

### CLI Menu Options
1. View Dashboard Summary
2. Add Income / Expense
3. View & Filter Transactions
4. Update / Delete Transactions
5. Monthly & Yearly Reports
6. Set & View Budgets
7. Manage Savings Goals
8. View Financial Health Score
9. Create & Restore Database Backups

---

## 10. Troubleshooting & Support

| Issue | Cause | Solution |
| :--- | :--- | :--- |
| `ModuleNotFoundError` | Virtualenv not activated | Run `venv\Scripts\activate` before starting app. |
| `Port 5000 in use` | Another process is running | Close other Flask/Python processes in Task Manager. |
| `Database Locked` | Concurrent unclosed connection | Restart app. Pytest automatically isolates test DBs. |
