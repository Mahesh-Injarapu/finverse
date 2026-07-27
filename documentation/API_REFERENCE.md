# FINVERSE 3D – API & ROUTE REFERENCE DOCUMENTATION

This document details all web routes, JSON API endpoints, authentication requirements, input parameters, and expected responses for **FINVERSE 3D**.

---

## 🔐 Authentication & Account Management (`auth_routes.py`)

### 1. GET / POST `/register`
- **Method:** `GET`, `POST`
- **Auth Required:** No
- **Purpose:** Render registration form and create new user accounts.
- **Form Inputs:**
  - `full_name` (string, min 2 chars)
  - `username` (string, 3–30 chars alphanumeric/underscore)
  - `email` (string, valid email)
  - `password` (string, 8+ chars with uppercase, lowercase, digit, special char)
  - `confirm_password` (string)
  - `preferred_currency` (string, default 'INR')
- **Response:** Redirect to `/login` on success or render template with flash error.

### 2. GET / POST `/login`
- **Method:** `GET`, `POST`
- **Auth Required:** No
- **Purpose:** Authenticate user and initiate session.
- **Form Inputs:**
  - `username_or_email` (string)
  - `password` (string)
- **Response:** Redirect to `/dashboard` on success or render template with error.

### 3. GET / POST `/logout`
- **Method:** `GET`, `POST`
- **Auth Required:** Yes
- **Purpose:** Terminate user session.
- **Response:** Redirect to `/login`.

### 4. GET / POST `/profile`
- **Method:** `GET`, `POST`
- **Auth Required:** Yes
- **Purpose:** Display user profile, update preferences, and list backups.

### 5. POST `/backup/create`
- **Method:** `POST`
- **Auth Required:** Yes
- **Purpose:** Trigger manual database backup creation.

### 6. POST `/backup/restore`
- **Method:** `POST`
- **Auth Required:** Yes
- **Form Inputs:** `filename` (string)
- **Purpose:** Safely restore database from selected backup file.

---

## 📊 Dashboard & Savings Goals (`dashboard_routes.py`)

### 1. GET `/dashboard`
- **Method:** `GET`
- **Auth Required:** Yes
- **Purpose:** Main financial dashboard interface.

### 2. GET `/api/dashboard/summary`
- **Method:** `GET`
- **Auth Required:** Yes
- **Response:** `JSON` object containing monthly totals, financial health breakdown, 6-month trend, and smart insights.

### 3. GET `/goals`
- **Method:** `GET`
- **Auth Required:** Yes
- **Purpose:** View user savings goals.

### 4. POST `/goals/add`
- **Method:** `POST`
- **Auth Required:** Yes
- **Form Inputs:** `goal_name`, `target_amount`, `saved_amount`, `target_date`

### 5. POST `/goals/<id>/contribute`
- **Method:** `POST`
- **Auth Required:** Yes
- **Form Inputs:** `amount`

### 6. POST `/goals/<id>/delete`
- **Method:** `POST`
- **Auth Required:** Yes

---

## 💳 Transactions (`transaction_routes.py`)

### 1. GET `/transactions`
- **Method:** `GET`
- **Auth Required:** Yes
- **Query Params:** `search`, `type`, `category`, `month`, `year`, `sort_by`
- **Purpose:** List, search, filter, and sort transactions.

### 2. POST `/transactions/add`
- **Method:** `POST`
- **Auth Required:** Yes
- **Form Inputs:** `transaction_type`, `amount`, `category`, `payment_method`, `transaction_date`, `description`

### 3. POST `/transactions/<id>/edit`
- **Method:** `POST`
- **Auth Required:** Yes

### 4. POST `/transactions/<id>/delete`
- **Method:** `POST`
- **Auth Required:** Yes

---

## 🎯 Budgets (`budget_routes.py`)

### 1. GET `/budgets`
- **Method:** `GET`
- **Auth Required:** Yes
- **Query Params:** `month`, `year`

### 2. POST `/budgets/add`
- **Method:** `POST`
- **Auth Required:** Yes
- **Form Inputs:** `category`, `amount`, `month`, `year`

### 3. POST `/budgets/<id>/delete`
- **Method:** `POST`
- **Auth Required:** Yes

---

## 📈 Analytics & Reports (`report_routes.py`)

### 1. GET `/reports`
- **Method:** `GET`
- **Auth Required:** Yes
- **Query Params:** `view` ('monthly' | 'yearly'), `month`, `year`

### 2. GET `/reports/export/csv`
- **Method:** `GET`
- **Auth Required:** Yes
- **Query Params:** Filter criteria
- **Response:** Downloadable CSV file (`text/csv`).

### 3. GET `/api/reports/category-expenses`
- **Method:** `GET`
- **Auth Required:** Yes
- **Response:** JSON object mapping category names to total expense amounts.

### 4. GET `/api/reports/monthly-trend`
- **Method:** `GET`
- **Auth Required:** Yes
- **Response:** JSON list of 6-month historical income and expense totals.
