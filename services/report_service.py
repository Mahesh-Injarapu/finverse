import csv
import io
from datetime import datetime, date
from calendar import month_name
from database.database import fetch_one, fetch_all
from services.budget_service import get_user_budgets_with_usage


def calculate_financial_health_score(user_id: int, month: int = None, year: int = None, db_path=None) -> dict:
    """Calculate transparent financial health score from 0 to 100."""
    now = datetime.now()
    m = month if month else now.month
    y = year if year else now.year

    # 1. Monthly Totals for Savings Rate & Expense-to-Income Stability
    inc_row = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'income'
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, m, y), db_path=db_path
    )
    exp_row = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'expense'
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, m, y), db_path=db_path
    )

    income = float(inc_row['total']) if (inc_row and inc_row['total']) else 0.0
    expense = float(exp_row['total']) if (exp_row and exp_row['total']) else 0.0
    savings = income - expense
    savings_rate = (savings / income * 100) if income > 0 else 0.0

    # Savings Rate Score (Max 40 points)
    if savings_rate >= 30:
        savings_score = 40
    elif savings_rate >= 20:
        savings_score = 32
    elif savings_rate >= 10:
        savings_score = 22
    elif savings_rate > 0:
        savings_score = 12
    else:
        savings_score = 0

    # 2. Budget Control Score (Max 30 points)
    budgets = get_user_budgets_with_usage(user_id, m, y, db_path=db_path)
    exceeded_count = sum(1 for b in budgets if b['spent'] > b['amount'])
    if not budgets:
        budget_score = 30  # Default full score if no budgets created yet
    elif exceeded_count == 0:
        budget_score = 30
    elif exceeded_count == 1:
        budget_score = 20
    elif exceeded_count == 2:
        budget_score = 10
    else:
        budget_score = 0

    # 3. Expense-to-Income Stability Score (Max 20 points)
    if income == 0 and expense == 0:
        stability_score = 20
    elif income == 0 and expense > 0:
        stability_score = 0
    else:
        exp_ratio = (expense / income) * 100
        if exp_ratio < 60:
            stability_score = 20
        elif exp_ratio < 80:
            stability_score = 14
        elif exp_ratio < 100:
            stability_score = 7
        else:
            stability_score = 0

    # 4. Tracking Activity Score (Max 10 points)
    tx_count_row = fetch_one(
        """SELECT COUNT(*) as count FROM transactions
           WHERE user_id = ?
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, m, y), db_path=db_path
    )
    tx_count = tx_count_row['count'] if tx_count_row else 0
    if tx_count >= 10:
        activity_score = 10
    elif tx_count >= 5:
        activity_score = 7
    elif tx_count >= 1:
        activity_score = 4
    else:
        activity_score = 0

    total_score = savings_score + budget_score + stability_score + activity_score

    if total_score >= 80:
        label = "Excellent"
        color = "success"
    elif total_score >= 60:
        label = "Good"
        color = "info"
    elif total_score >= 40:
        label = "Needs Attention"
        color = "warning"
    else:
        label = "Critical"
        color = "danger"

    return {
        'total_score': total_score,
        'label': label,
        'color_class': color,
        'breakdown': {
            'savings_score': savings_score,
            'budget_score': budget_score,
            'stability_score': stability_score,
            'activity_score': activity_score,
            'savings_rate': round(savings_rate, 2),
            'exceeded_budgets_count': exceeded_count,
            'transaction_count': tx_count
        }
    }


def get_monthly_report(user_id: int, month: int, year: int, db_path=None) -> dict:
    """Generate comprehensive monthly report statistics."""
    # Income & Expense Totals
    inc = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'income'
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, month, year), db_path=db_path
    )
    exp = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'expense'
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, month, year), db_path=db_path
    )

    total_income = float(inc['total']) if (inc and inc['total']) else 0.0
    total_expense = float(exp['total']) if (exp and exp['total']) else 0.0
    total_savings = round(total_income - total_expense, 2)
    savings_rate = round((total_savings / total_income * 100), 2) if total_income > 0 else 0.0

    # Category Expenses
    cat_rows = fetch_all(
        """SELECT category, SUM(amount) as amount FROM transactions
           WHERE user_id = ? AND transaction_type = 'expense'
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?
           GROUP BY category ORDER BY amount DESC""",
        (user_id, month, year), db_path=db_path
    )

    highest_category = cat_rows[0]['category'] if cat_rows else 'N/A'
    category_expenses = {r['category']: float(r['amount']) for r in cat_rows}

    # Number of transactions and Highest Individual Expense
    stats_row = fetch_one(
        """SELECT COUNT(*) as tx_count, MAX(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END) as max_expense
           FROM transactions
           WHERE user_id = ?
             AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, month, year), db_path=db_path
    )

    tx_count = stats_row['tx_count'] if stats_row else 0
    highest_expense = float(stats_row['max_expense']) if (stats_row and stats_row['max_expense']) else 0.0

    # Budget Performance
    budgets = get_user_budgets_with_usage(user_id, month, year, db_path=db_path)

    return {
        'month': month,
        'month_name': month_name[month],
        'year': year,
        'total_income': total_income,
        'total_expense': total_expense,
        'total_savings': total_savings,
        'savings_rate': savings_rate,
        'category_expenses': category_expenses,
        'highest_category': highest_category,
        'transaction_count': tx_count,
        'highest_expense': highest_expense,
        'budgets': budgets
    }


def get_yearly_report(user_id: int, year: int, db_path=None) -> dict:
    """Generate comprehensive yearly report statistics."""
    inc = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'income'
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, year), db_path=db_path
    )
    exp = fetch_one(
        """SELECT SUM(amount) as total FROM transactions
           WHERE user_id = ? AND transaction_type = 'expense'
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
        (user_id, year), db_path=db_path
    )

    yearly_income = float(inc['total']) if (inc and inc['total']) else 0.0
    yearly_expense = float(exp['total']) if (exp and exp['total']) else 0.0
    yearly_savings = round(yearly_income - yearly_expense, 2)

    avg_monthly_income = round(yearly_income / 12, 2)
    avg_monthly_expense = round(yearly_expense / 12, 2)

    # Monthly breakdown for year
    monthly_breakdown = []
    best_savings_month = {'month': 'N/A', 'amount': 0.0}
    highest_spending_month = {'month': 'N/A', 'amount': 0.0}
    max_savings_val = -float('inf')
    max_expense_val = -1.0

    for m in range(1, 13):
        m_inc = fetch_one(
            """SELECT SUM(amount) as total FROM transactions
               WHERE user_id = ? AND transaction_type = 'income'
                 AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
                 AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
            (user_id, m, year), db_path=db_path
        )
        m_exp = fetch_one(
            """SELECT SUM(amount) as total FROM transactions
               WHERE user_id = ? AND transaction_type = 'expense'
                 AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
                 AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
            (user_id, m, year), db_path=db_path
        )

        i_val = float(m_inc['total']) if (m_inc and m_inc['total']) else 0.0
        e_val = float(m_exp['total']) if (m_exp and m_exp['total']) else 0.0
        s_val = i_val - e_val

        monthly_breakdown.append({
            'month': m,
            'month_name': month_name[m],
            'income': i_val,
            'expense': e_val,
            'savings': s_val
        })

        if s_val > max_savings_val:
            max_savings_val = s_val
            best_savings_month = {'month': month_name[m], 'amount': s_val}

        if e_val > max_expense_val:
            max_expense_val = e_val
            highest_spending_month = {'month': month_name[m], 'amount': e_val}

    # Category Breakdown for full year
    cat_rows = fetch_all(
        """SELECT category, SUM(amount) as amount FROM transactions
           WHERE user_id = ? AND transaction_type = 'expense'
             AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?
           GROUP BY category ORDER BY amount DESC""",
        (user_id, year), db_path=db_path
    )
    category_expenses = {r['category']: float(r['amount']) for r in cat_rows}

    return {
        'year': year,
        'yearly_income': yearly_income,
        'yearly_expense': yearly_expense,
        'yearly_savings': yearly_savings,
        'avg_monthly_income': avg_monthly_income,
        'avg_monthly_expense': avg_monthly_expense,
        'best_savings_month': best_savings_month,
        'highest_spending_month': highest_spending_month,
        'monthly_breakdown': monthly_breakdown,
        'category_expenses': category_expenses
    }


def get_six_month_trend(user_id: int, db_path=None) -> list[dict]:
    """Get 6-month historical income versus expense trend data for Chart.js."""
    today = date.today()
    trend_data = []

    # Generate last 6 months in order
    for i in range(5, -1, -1):
        # Subtract i months
        m = today.month - i
        y = today.year
        while m <= 0:
            m += 12
            y -= 1

        inc = fetch_one(
            """SELECT SUM(amount) as total FROM transactions
               WHERE user_id = ? AND transaction_type = 'income'
                 AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
                 AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
            (user_id, m, y), db_path=db_path
        )
        exp = fetch_one(
            """SELECT SUM(amount) as total FROM transactions
               WHERE user_id = ? AND transaction_type = 'expense'
                 AND CAST(strftime('%m', transaction_date) AS INTEGER) = ?
                 AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?""",
            (user_id, m, y), db_path=db_path
        )

        trend_data.append({
            'month_label': f"{month_name[m][:3]} {y}",
            'income': float(inc['total']) if (inc and inc['total']) else 0.0,
            'expense': float(exp['total']) if (exp and exp['total']) else 0.0
        })

    return trend_data


def generate_transactions_csv(transactions: list[dict]) -> str:
    """Generate CSV string dynamically from transaction dictionary list."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow(['ID', 'Type', 'Amount (INR)', 'Category', 'Payment Method', 'Description', 'Date'])

    for tx in transactions:
        writer.writerow([
            tx.get('id', ''),
            tx.get('transaction_type', '').capitalize(),
            f"{tx.get('amount', 0.0):.2f}",
            tx.get('category', ''),
            tx.get('payment_method', ''),
            tx.get('description', ''),
            tx.get('transaction_date', '')
        ])

    return output.getvalue()
