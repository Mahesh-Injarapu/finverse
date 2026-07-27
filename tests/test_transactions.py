import pytest
from datetime import datetime
from services.auth_service import register_user
from services.transaction_service import (
    add_transaction, get_transaction_by_id, update_transaction,
    delete_transaction, get_user_transactions
)


def test_transaction_crud_and_validation(test_db_path, registered_user):
    """Test full transaction lifecycle: create, read, update, delete, invalid amount."""
    user_id = registered_user['id']
    today = datetime.now().strftime('%Y-%m-%d')

    # 1. Invalid amount test
    s_err, msg_err, _ = add_transaction(user_id, 'income', -500, 'Salary', today, db_path=test_db_path)
    assert s_err is False

    # 2. Add income
    s_inc, _, tx_inc = add_transaction(user_id, 'income', 50000.0, 'Salary', today, 'Bank Transfer', 'Monthly salary', db_path=test_db_path)
    assert s_inc is True
    assert tx_inc['amount'] == 50000.0

    # 3. Add expense
    s_exp, _, tx_exp = add_transaction(user_id, 'expense', 1500.0, 'Food', today, 'UPI', 'Dinner', db_path=test_db_path)
    assert s_exp is True
    assert tx_exp['amount'] == 1500.0

    # 4. Update expense
    s_upd, _, tx_upd = update_transaction(tx_exp['id'], user_id, 'expense', 1800.0, 'Food', today, 'UPI', 'Dinner updated', db_path=test_db_path)
    assert s_upd is True
    assert tx_upd['amount'] == 1800.0

    # 5. Delete transaction
    s_del, _ = delete_transaction(tx_exp['id'], user_id, db_path=test_db_path)
    assert s_del is True
    assert get_transaction_by_id(tx_exp['id'], user_id, db_path=test_db_path) is None


def test_user_ownership_isolation(test_db_path, registered_user):
    """Test that User B cannot access or modify User A's transactions."""
    user_a_id = registered_user['id']
    
    # Register User B
    _, _, user_b = register_user("User B", "user_b", "b@example.com", "Password123!", "Password123!", db_path=test_db_path)
    user_b_id = user_b['id']

    today = datetime.now().strftime('%Y-%m-%d')
    _, _, tx_a = add_transaction(user_a_id, 'income', 10000.0, 'Salary', today, db_path=test_db_path)

    # User B tries to view User A's transaction
    assert get_transaction_by_id(tx_a['id'], user_b_id, db_path=test_db_path) is None

    # User B tries to delete User A's transaction
    s_del, msg = delete_transaction(tx_a['id'], user_b_id, db_path=test_db_path)
    assert s_del is False
    assert "access denied" in msg.lower() or "not found" in msg.lower()
