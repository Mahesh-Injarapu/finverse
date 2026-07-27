import pytest
from datetime import datetime
from services.budget_service import add_budget, get_user_budgets_with_usage
from services.transaction_service import add_transaction


def test_budget_creation_and_duplicates(test_db_path, registered_user):
    """Test category budget creation and unique constraint validation."""
    u_id = registered_user['id']
    now = datetime.now()

    # 1. Create budget
    s_b1, msg1, b1 = add_budget(u_id, 'Food', 5000.0, now.month, now.year, db_path=test_db_path)
    assert s_b1 is True
    assert b1['amount'] == 5000.0

    # 2. Prevent duplicate budget for same category/month/year
    s_b2, msg2, b2 = add_budget(u_id, 'Food', 6000.0, now.month, now.year, db_path=test_db_path)
    assert s_b2 is False
    assert "already exists" in msg2


def test_budget_usage_calculation_and_exceeded_status(test_db_path, registered_user):
    """Test spending calculations against budget limits and exceeded warning status."""
    u_id = registered_user['id']
    now = datetime.now()
    today_str = now.strftime('%Y-%m-%d')

    # Create budget of 2000 for Food
    add_budget(u_id, 'Food', 2000.0, now.month, now.year, db_path=test_db_path)

    # Add expense of 2500 for Food
    add_transaction(u_id, 'expense', 2500.0, 'Food', today_str, db_path=test_db_path)

    budgets = get_user_budgets_with_usage(u_id, now.month, now.year, db_path=test_db_path)
    food_b = next(b for b in budgets if b['category'] == 'Food')

    assert food_b['spent'] == 2500.0
    assert food_b['exceeded'] == 500.0
    assert food_b['status'] == 'Exceeded'
    assert food_b['status_class'] == 'danger'
