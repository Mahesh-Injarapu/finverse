from datetime import datetime
from database.database import execute_query, fetch_one, fetch_all
from models.savings_goal import SavingsGoal


def validate_goal_input(goal_name: str, target_amount: float, target_date: str = None) -> tuple[bool, str]:
    """Validate savings goal properties."""
    if not goal_name or len(goal_name.strip()) < 2:
        return False, "Goal name must be at least 2 characters long."

    try:
        t_amount = float(target_amount)
        if t_amount <= 0:
            return False, "Target amount must be greater than zero."
    except (ValueError, TypeError):
        return False, "Invalid target amount."

    if target_date:
        try:
            datetime.strptime(target_date, '%Y-%m-%d')
        except ValueError:
            return False, "Invalid date format. Expected YYYY-MM-DD."

    return True, ""


def add_savings_goal(user_id: int, goal_name: str, target_amount: float, saved_amount: float = 0.0, target_date: str = None, db_path=None) -> tuple[bool, str, dict]:
    """Create a new savings goal."""
    is_valid, err_msg = validate_goal_input(goal_name, target_amount, target_date)
    if not is_valid:
        return False, err_msg, None

    saved_val = max(0.0, float(saved_amount))
    target_val = float(target_amount)
    status = 'completed' if saved_val >= target_val else 'active'

    query = """
        INSERT INTO savings_goals (user_id, goal_name, target_amount, saved_amount, target_date, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """
    g_id, _ = execute_query(
        query,
        (user_id, goal_name.strip(), target_val, saved_val, target_date if target_date else None, status),
        db_path=db_path
    )
    g_data = fetch_one("SELECT * FROM savings_goals WHERE id = ?", (g_id,), db_path=db_path)
    return True, "Savings goal created successfully!", SavingsGoal.from_dict(g_data).to_dict()


def update_savings_goal(goal_id: int, user_id: int, goal_name: str, target_amount: float, target_date: str = None, db_path=None) -> tuple[bool, str, dict]:
    """Update goal properties with ownership check."""
    existing = fetch_one("SELECT * FROM savings_goals WHERE id = ? AND user_id = ?", (goal_id, user_id), db_path=db_path)
    if not existing:
        return False, "Savings goal not found or access denied.", None

    is_valid, err_msg = validate_goal_input(goal_name, target_amount, target_date)
    if not is_valid:
        return False, err_msg, None

    saved_val = float(existing['saved_amount'])
    target_val = float(target_amount)
    status = 'completed' if saved_val >= target_val else 'active'

    query = """
        UPDATE savings_goals
        SET goal_name = ?, target_amount = ?, target_date = ?, status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """
    execute_query(query, (goal_name.strip(), target_val, target_date if target_date else None, status, goal_id, user_id), db_path=db_path)
    updated_data = fetch_one("SELECT * FROM savings_goals WHERE id = ?", (goal_id,), db_path=db_path)
    return True, "Savings goal updated successfully!", SavingsGoal.from_dict(updated_data).to_dict()


def contribute_to_goal(goal_id: int, user_id: int, contribution_amount: float, db_path=None) -> tuple[bool, str, dict]:
    """Add saved money to a goal and auto mark complete if target reached."""
    existing = fetch_one("SELECT * FROM savings_goals WHERE id = ? AND user_id = ?", (goal_id, user_id), db_path=db_path)
    if not existing:
        return False, "Savings goal not found or access denied.", None

    try:
        contrib = float(contribution_amount)
        if contrib <= 0:
            return False, "Contribution amount must be greater than zero."
    except (ValueError, TypeError):
        return False, "Invalid contribution amount."

    current_saved = float(existing['saved_amount'])
    target_val = float(existing['target_amount'])
    new_saved = current_saved + contrib
    new_status = 'completed' if new_saved >= target_val else 'active'

    query = """
        UPDATE savings_goals
        SET saved_amount = ?, status = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """
    execute_query(query, (new_saved, new_status, goal_id, user_id), db_path=db_path)

    updated_data = fetch_one("SELECT * FROM savings_goals WHERE id = ?", (goal_id,), db_path=db_path)
    msg = "Goal achieved! 🎉" if new_status == 'completed' else "Contribution recorded successfully!"
    return True, msg, SavingsGoal.from_dict(updated_data).to_dict()


def delete_savings_goal(goal_id: int, user_id: int, db_path=None) -> tuple[bool, str]:
    """Delete a savings goal record."""
    _, count = execute_query("DELETE FROM savings_goals WHERE id = ? AND user_id = ?", (goal_id, user_id), db_path=db_path)
    if count > 0:
        return True, "Savings goal deleted successfully!"
    return False, "Goal not found or access denied."


def get_user_savings_goals(user_id: int, db_path=None) -> list[dict]:
    """Get user's savings goals with calculated progress metrics."""
    rows = fetch_all("SELECT * FROM savings_goals WHERE user_id = ? ORDER BY status ASC, created_at DESC", (user_id,), db_path=db_path)
    
    today = datetime.now().date()
    goals = []
    for r in rows:
        g = SavingsGoal.from_dict(r).to_dict()
        target = g['target_amount']
        saved = g['saved_amount']
        progress = round((saved / target) * 100, 2) if target > 0 else 0.0
        remaining = round(max(0.0, target - saved), 2)

        days_remaining = None
        if g['target_date']:
            try:
                t_date = datetime.strptime(g['target_date'], '%Y-%m-%d').date()
                delta = (t_date - today).days
                days_remaining = max(0, delta)
            except ValueError:
                days_remaining = None

        g.update({
            'progress_percentage': min(100.0, progress),
            'remaining_amount': remaining,
            'days_remaining': days_remaining
        })
        goals.append(g)
    return goals
