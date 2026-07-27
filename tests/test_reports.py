import pytest
from datetime import datetime
from services.transaction_service import add_transaction
from services.report_service import (
    get_monthly_report, get_yearly_report, calculate_financial_health_score
)


def test_empty_dataset_reports(test_db_path, registered_user):
    """Test that report functions return safe zeroed statistics when no data exists."""
    u_id = registered_user['id']
    now = datetime.now()

    monthly = get_monthly_report(u_id, now.month, now.year, db_path=test_db_path)
    assert monthly['total_income'] == 0.0
    assert monthly['total_expense'] == 0.0
    assert monthly['total_savings'] == 0.0
    assert monthly['savings_rate'] == 0.0

    yearly = get_yearly_report(u_id, now.year, db_path=test_db_path)
    assert yearly['yearly_income'] == 0.0
    assert yearly['yearly_expense'] == 0.0

    health = calculate_financial_health_score(u_id, now.month, now.year, db_path=test_db_path)
    assert 0 <= health['total_score'] <= 100


def test_monthly_and_yearly_report_calculations(test_db_path, registered_user):
    """Test income, expense, savings, and savings rate calculations."""
    u_id = registered_user['id']
    now = datetime.now()
    today_str = now.strftime('%Y-%m-%d')

    # Add 100,000 Income & 30,000 Expense
    add_transaction(u_id, 'income', 100000.0, 'Salary', today_str, db_path=test_db_path)
    add_transaction(u_id, 'expense', 30000.0, 'Rent', today_str, db_path=test_db_path)

    monthly = get_monthly_report(u_id, now.month, now.year, db_path=test_db_path)
    assert monthly['total_income'] == 100000.0
    assert monthly['total_expense'] == 30000.0
    assert monthly['total_savings'] == 70000.0
    assert monthly['savings_rate'] == 70.0  # (70000/100000)*100

    yearly = get_yearly_report(u_id, now.year, db_path=test_db_path)
    assert yearly['yearly_income'] == 100000.0
    assert yearly['yearly_expense'] == 30000.0
    assert yearly['yearly_savings'] == 70000.0
