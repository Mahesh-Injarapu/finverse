# FINVERSE 3D – DATABASE DESIGN DOCUMENTATION

## 📐 Overview
The FINVERSE 3D relational database is managed using **SQLite3** with foreign key constraints enforced (`PRAGMA foreign_keys = ON;`). Data access utilizes parameterized queries and standard SQLite row factories.

---

## 🗂️ Mermaid Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ TRANSACTIONS : "owns"
    USERS ||--o{ BUDGETS : "sets"
    USERS ||--o{ SAVINGS_GOALS : "tracks"
    USERS ||--o{ ACHIEVEMENTS : "earns"

    USERS {
        int id PK
        string full_name
        string username UK
        string email UK
        string password_hash
        string preferred_currency
        string theme
        timestamp created_at
        timestamp updated_at
    }

    TRANSACTIONS {
        int id PK
        int user_id FK
        string transaction_type
        real amount
        string category
        string payment_method
        string description
        date transaction_date
        timestamp created_at
        timestamp updated_at
    }

    BUDGETS {
        int id PK
        int user_id FK
        string category
        real amount
        int month
        int year
        timestamp created_at
        timestamp updated_at
    }

    SAVINGS_GOALS {
        int id PK
        int user_id FK
        string goal_name
        real target_amount
        real saved_amount
        date target_date
        string status
        timestamp created_at
        timestamp updated_at
    }

    ACHIEVEMENTS {
        int id PK
        int user_id FK
        string badge_name
        string badge_description
        timestamp earned_at
    }

    LOGIN_ATTEMPTS {
        int id PK
        string username_or_email
        int success
        timestamp attempted_at
    }
```

---

## 📑 Table Schema Specifications

### 1. `users` Table
Stores user credentials and preferences.
- `id` (INTEGER, Primary Key, Auto-increment)
- `full_name` (TEXT, NOT NULL)
- `username` (TEXT, NOT NULL, UNIQUE, NOCASE)
- `email` (TEXT, NOT NULL, UNIQUE, NOCASE)
- `password_hash` (TEXT, NOT NULL)
- `preferred_currency` (TEXT, DEFAULT 'INR')
- `theme` (TEXT, DEFAULT 'dark')
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)

### 2. `transactions` Table
Stores financial income and expense entries.
- `id` (INTEGER, Primary Key, Auto-increment)
- `user_id` (INTEGER, NOT NULL, Foreign Key -> `users(id)` ON DELETE CASCADE)
- `transaction_type` (TEXT, NOT NULL, CHECK in ('income', 'expense'))
- `amount` (REAL, NOT NULL, CHECK > 0)
- `category` (TEXT, NOT NULL)
- `payment_method` (TEXT, NOT NULL, DEFAULT 'Cash')
- `description` (TEXT)
- `transaction_date` (DATE, NOT NULL)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)

### 3. `budgets` Table
Stores category budget limits for a given month and year.
- `id` (INTEGER, Primary Key, Auto-increment)
- `user_id` (INTEGER, NOT NULL, Foreign Key -> `users(id)` ON DELETE CASCADE)
- `category` (TEXT, NOT NULL)
- `amount` (REAL, NOT NULL, CHECK > 0)
- `month` (INTEGER, NOT NULL, CHECK between 1 and 12)
- `year` (INTEGER, NOT NULL)
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- **Constraint:** `UNIQUE(user_id, category, month, year)`

### 4. `savings_goals` Table
Stores savings target goals and progress metrics.
- `id` (INTEGER, Primary Key, Auto-increment)
- `user_id` (INTEGER, NOT NULL, Foreign Key -> `users(id)` ON DELETE CASCADE)
- `goal_name` (TEXT, NOT NULL)
- `target_amount` (REAL, NOT NULL, CHECK > 0)
- `saved_amount` (REAL, NOT NULL, DEFAULT 0, CHECK >= 0)
- `target_date` (DATE)
- `status` (TEXT, NOT NULL, DEFAULT 'active')
- `created_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)

### 5. `achievements` Table
Stores badges earned by users.
- `id` (INTEGER, Primary Key, Auto-increment)
- `user_id` (INTEGER, NOT NULL, Foreign Key -> `users(id)` ON DELETE CASCADE)
- `badge_name` (TEXT, NOT NULL)
- `badge_description` (TEXT)
- `earned_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)
- **Constraint:** `UNIQUE(user_id, badge_name)`

### 6. `login_attempts` Table
Tracks security login attempts.
- `id` (INTEGER, Primary Key, Auto-increment)
- `username_or_email` (TEXT, NOT NULL)
- `success` (INTEGER, NOT NULL, DEFAULT 0)
- `attempted_at` (TIMESTAMP, DEFAULT CURRENT_TIMESTAMP)

---

## ⚡ Database Indexes
- `idx_transactions_user_id` on `transactions(user_id)`
- `idx_transactions_date` on `transactions(transaction_date)`
- `idx_transactions_category` on `transactions(category)`
- `idx_budgets_user_id` on `budgets(user_id)`
- `idx_savings_goals_user_id` on `savings_goals(user_id)`
