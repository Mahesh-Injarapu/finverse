from datetime import datetime
from database.database import execute_query, fetch_one, fetch_all
from models.transaction import Transaction

INCOME_CATEGORIES = ['Salary', 'Freelancing', 'Business', 'Investment', 'Gift', 'Other']
EXPENSE_CATEGORIES = ['Food', 'Rent', 'Travel', 'Shopping', 'Education', 'Medical', 'Entertainment', 'Bills', 'Other']
PAYMENT_METHODS = ['Cash', 'UPI', 'Debit Card', 'Credit Card', 'Bank Transfer']


def validate_transaction_input(transaction_type: str, amount: float, category: str, transaction_date: str, payment_method: str = 'Cash') -> tuple[bool, str]:
    """Validate transaction properties."""
    if transaction_type not in ('income', 'expense'):
        return False, "Transaction type must be 'income' or 'expense'."

    try:
        amount_val = float(amount)
        if amount_val <= 0:
            return False, "Amount must be greater than zero."
    except (ValueError, TypeError):
        return False, "Invalid transaction amount."

    valid_cats = INCOME_CATEGORIES if transaction_type == 'income' else EXPENSE_CATEGORIES
    if not category or category not in valid_cats:
        return False, f"Category must be one of: {', '.join(valid_cats)}"

    if payment_method and payment_method not in PAYMENT_METHODS:
        return False, f"Payment method must be one of: {', '.join(PAYMENT_METHODS)}"

    if not transaction_date:
        return False, "Transaction date is required."

    try:
        datetime.strptime(transaction_date, '%Y-%m-%d')
    except ValueError:
        return False, "Invalid date format. Expected YYYY-MM-DD."

    return True, ""


def add_transaction(user_id: int, transaction_type: str, amount: float, category: str, transaction_date: str, payment_method: str = 'Cash', description: str = '', db_path=None) -> tuple[bool, str, dict]:
    """Create a new transaction for the user."""
    is_valid, err_msg = validate_transaction_input(transaction_type, amount, category, transaction_date, payment_method)
    if not is_valid:
        return False, err_msg, None

    query = """
        INSERT INTO transactions (user_id, transaction_type, amount, category, payment_method, description, transaction_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    tx_id, _ = execute_query(
        query,
        (user_id, transaction_type, float(amount), category, payment_method, description.strip() if description else '', transaction_date),
        db_path=db_path
    )

    tx_data = fetch_one("SELECT * FROM transactions WHERE id = ?", (tx_id,), db_path=db_path)
    return True, "Transaction added successfully!", Transaction.from_dict(tx_data).to_dict()


def get_transaction_by_id(tx_id: int, user_id: int, db_path=None) -> dict:
    """Retrieve transaction by ID ensuring user ownership."""
    tx_data = fetch_one("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id), db_path=db_path)
    if tx_data:
        return Transaction.from_dict(tx_data).to_dict()
    return None


def update_transaction(tx_id: int, user_id: int, transaction_type: str, amount: float, category: str, transaction_date: str, payment_method: str = 'Cash', description: str = '', db_path=None) -> tuple[bool, str, dict]:
    """Update an existing transaction with ownership verification."""
    existing = get_transaction_by_id(tx_id, user_id, db_path=db_path)
    if not existing:
        return False, "Transaction not found or access denied.", None

    is_valid, err_msg = validate_transaction_input(transaction_type, amount, category, transaction_date, payment_method)
    if not is_valid:
        return False, err_msg, None

    query = """
        UPDATE transactions
        SET transaction_type = ?, amount = ?, category = ?, payment_method = ?, description = ?, transaction_date = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND user_id = ?
    """
    execute_query(
        query,
        (transaction_type, float(amount), category, payment_method, description.strip() if description else '', transaction_date, tx_id, user_id),
        db_path=db_path
    )

    updated_data = fetch_one("SELECT * FROM transactions WHERE id = ?", (tx_id,), db_path=db_path)
    return True, "Transaction updated successfully!", Transaction.from_dict(updated_data).to_dict()


def delete_transaction(tx_id: int, user_id: int, db_path=None) -> tuple[bool, str]:
    """Delete a transaction with ownership verification."""
    existing = get_transaction_by_id(tx_id, user_id, db_path=db_path)
    if not existing:
        return False, "Transaction not found or access denied."

    _, count = execute_query("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id), db_path=db_path)
    if count > 0:
        return True, "Transaction deleted successfully!"
    return False, "Failed to delete transaction."


def get_user_transactions(user_id: int, search: str = None, tx_type: str = None, category: str = None, month: int = None, year: int = None, sort_by: str = 'newest', limit: int = None, offset: int = None, db_path=None) -> list[dict]:
    """Search, filter, and sort transactions for a specific user."""
    query = "SELECT * FROM transactions WHERE user_id = ?"
    params = [user_id]

    if tx_type and tx_type in ('income', 'expense'):
        query += " AND transaction_type = ?"
        params.append(tx_type)

    if category:
        query += " AND category = ?"
        params.append(category)

    if search:
        query += " AND (description LIKE ? OR category LIKE ?)"
        term = f"%{search.strip()}%"
        params.extend([term, term])

    if month:
        query += " AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?"
        params.append(int(month))

    if year:
        query += " AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?"
        params.append(int(year))

    # Order Clause
    sort_orders = {
        'newest': 'transaction_date DESC, id DESC',
        'oldest': 'transaction_date ASC, id ASC',
        'highest': 'amount DESC',
        'lowest': 'amount ASC'
    }
    query += f" ORDER BY {sort_orders.get(sort_by, 'transaction_date DESC, id DESC')}"

    if limit is not None:
        query += " LIMIT ?"
        params.append(int(limit))
        if offset is not None:
            query += " OFFSET ?"
            params.append(int(offset))

    rows = fetch_all(query, params, db_path=db_path)
    return [Transaction.from_dict(r).to_dict() for r in rows]
