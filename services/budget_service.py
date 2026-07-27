from database.database import execute_query, fetch_one, fetch_all
from models.budget import Budget
from services.transaction_service import EXPENSE_CATEGORIES


def validate_budget_input(category: str, amount: float, month: int, year: int) -> tuple[bool, str]:
    """Validate budget properties."""
    if not category or category not in EXPENSE_CATEGORIES:
        return False, f"Category must be one of: {', '.join(EXPENSE_CATEGORIES)}"

    try:
        amount_val = float(amount)
        if amount_val <= 0:
            return False, "Budget amount must be greater than zero."
    except (ValueError, TypeError):
        return False, "Invalid budget amount."

    try:
        m = int(month)
        if m < 1 or m > 12:
            return False, "Month must be between 1 and 12."
    except (ValueError, TypeError):
        return False, "Invalid month."

    try:
        y = int(year)
        if y < 2000 or y > 2100:
            return False, "Invalid year."
    except (ValueError, TypeError):
        return False, "Invalid year."

    return True, ""


def get_budget_status(spent: float, total_budget: float) -> tuple[str, str, str]:
    """Calculate budget usage percentage, status badge, and alert message."""
    if total_budget <= 0:
        return 'Safe', 'safe', 'No budget limit set.'

    percentage = round((spent / total_budget) * 100, 2)
    
    if percentage >= 100:
        return 'Exceeded', 'danger', f'Budget exceeded by ₹{round(spent - total_budget, 2):,.2f}!'
    elif percentage >= 90:
        return 'Critical', 'warning', 'Critical! You have used over 90% of this budget.'
    elif percentage >= 70:
        return 'Warning', 'info', 'Warning: Spending is over 70% of budget.'
    else:
        return 'Safe', 'success', 'Spending is within safe limits.'


def add_budget(user_id: int, category: str, amount: float, month: int, year: int, db_path=None) -> tuple[bool, str, dict]:
    """Add a category budget for a specific month and year."""
    is_valid, err_msg = validate_budget_input(category, amount, month, year)
    if not is_valid:
        return False, err_msg, None

    # Check for duplicate budget for user/category/month/year
    existing = fetch_one(
        "SELECT id FROM budgets WHERE user_id = ? AND category = ? AND month = ? AND year = ?",
        (user_id, category, int(month), int(year)),
        db_path=db_path
    )
    if existing:
        return False, f"A budget for {category} in {month}/{year} already exists.", None

    query = """
        INSERT INTO budgets (user_id, category, amount, month, year)
        VALUES (?, ?, ?, ?, ?)
    """
    b_id, _ = execute_query(query, (user_id, category, float(amount), int(month), int(year)), db_path=db_path)
    b_data = fetch_one("SELECT * FROM budgets WHERE id = ?", (b_id,), db_path=db_path)
    return True, "Budget created successfully!", Budget.from_dict(b_data).to_dict()


def update_budget(budget_id: int, user_id: int, category: str, amount: float, month: int, year: int, db_path=None) -> tuple[bool, str, dict]:
    """Update existing budget with unique check and ownership verification."""
    existing = fetch_one("SELECT * FROM budgets WHERE id = ? AND user_id = ?", (budget_id, user_id), db_path=db_path)
    if not existing:
        return False, "Budget not found or access denied.", None

    is_valid, err_msg = validate_budget_input(category, amount, month, year)
    if not is_valid:
        return False, err_msg, None

    # Check duplicate if changing category/month/year
    dup = fetch_one(
        "SELECT id FROM budgets WHERE user_id = ? AND category = ? AND month = ? AND year = ? AND id != ?",
        (user_id, category, int(month), int(year), budget_id),
        db_path=db_path
    )
    if dup:
        return False, f"Another budget for {category} in {month}/{year} already exists.", None

    query = """
        UPDATE budgets
        SET category = ?, amount = ?, month = ?, year = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """
    execute_query(query, (category, float(amount), int(month), int(year), budget_id, user_id), db_path=db_path)
    updated_data = fetch_one("SELECT * FROM budgets WHERE id = ?", (budget_id,), db_path=db_path)
    return True, "Budget updated successfully!", Budget.from_dict(updated_data).to_dict()


def delete_budget(budget_id: int, user_id: int, db_path=None) -> tuple[bool, str]:
    """Delete budget record with ownership verification."""
    _, count = execute_query("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, user_id), db_path=db_path)
    if count > 0:
        return True, "Budget deleted successfully!"
    return False, "Budget not found or access denied."


def get_user_budgets_with_usage(user_id: int, month: int, year: int, db_path=None) -> list[dict]:
    """Get all budgets for a given month/year with actual spent amounts and status."""
    budgets = fetch_all(
        "SELECT * FROM budgets WHERE user_id = ? AND month = ? AND year = ?",
        (user_id, int(month), int(year)),
        db_path=db_path
    )

    result = []
    for b in budgets:
        b_obj = Budget.from_dict(b).to_dict()
        category = b_obj['category']
        b_amount = b_obj['amount']

        # Calculate total expenses for this user, category, month, year
        spent_row = fetch_one(
            """
            SELECT SUM(amount) as total_spent FROM transactions
            WHERE user_id = ? AND transaction_type = 'expense' AND category = ?
              AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
              AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?
            """,
            (user_id, category, int(month), int(year)),
            db_path=db_path
        )

        spent = float(spent_row['total_spent']) if (spent_row and spent_row['total_spent']) else 0.0
        remaining = round(b_amount - spent, 2)
        exceeded = round(spent - b_amount, 2) if spent > b_amount else 0.0
        percentage = round((spent / b_amount) * 100, 2) if b_amount > 0 else 0.0
        status, status_class, alert_msg = get_budget_status(spent, b_amount)

        b_obj.update({
            'spent': spent,
            'remaining': remaining,
            'exceeded': exceeded,
            'percentage': percentage,
            'status': status,
            'status_class': status_class,
            'alert_message': alert_msg
        })
        result.append(b_obj)

    return result
