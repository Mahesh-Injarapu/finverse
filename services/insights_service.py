from datetime import datetime, date
from database.database import fetch_one, fetch_all
from services.budget_service import get_user_budgets_with_usage
from services.savings_goal_service import get_user_savings_goals


def generate_smart_insights(user_id: int, db_path=None) -> list[dict]:
    """Generate up to 5 rule-based financial insights for the user."""
    insights = []
    now = datetime.now()
    cur_m = now.month
    cur_y = now.year

    # Previous Month & Year calculation
    prev_m = cur_m - 1
    prev_y = cur_y
    if prev_m == 0:
        prev_m = 12
        prev_y -= 1

    # 1. Budget Exceeded or Critical Warning
    budgets = get_user_budgets_with_usage(user_id, cur_m, cur_y, db_path=db_path)
    for b in budgets:
        if b['percentage'] >= 100:
            insights.append({
                'title': f"Budget Exceeded: {b['category']}",
                'message': f"You have spent ₹{b['spent']:,.2f}, exceeding your ₹{b['amount']:,.2f} budget limit by ₹{b['exceeded']:,.2f}.",
                'severity': 'danger',
                'icon': 'alert-circle'
            })
        elif b['percentage'] >= 90:
            insights.append({
                'title': f"Budget Alert: {b['category']}",
                'message': f"You have used {b['percentage']:.1f}% of your {b['category']} budget for this month.",
                'severity': 'warning',
                'icon': 'alert-triangle'
            })

    # 2. Income & Expense Comparison for current vs previous month
    cur_inc_row = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'income' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, cur_m, cur_y), db_path=db_path
    )
    cur_exp_row = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'expense' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, cur_m, cur_y), db_path=db_path
    )
    prev_inc_row = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'income' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, prev_m, prev_y), db_path=db_path
    )
    prev_exp_row = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'expense' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, prev_m, prev_y), db_path=db_path
    )

    cur_inc = float(cur_inc_row['t']) if (cur_inc_row and cur_inc_row['t']) else 0.0
    cur_exp = float(cur_exp_row['t']) if (cur_exp_row and cur_exp_row['t']) else 0.0
    prev_inc = float(prev_inc_row['t']) if (prev_inc_row and prev_inc_row['t']) else 0.0
    prev_exp = float(prev_exp_row['t']) if (prev_exp_row and prev_exp_row['t']) else 0.0

    # Insight: No income recorded
    if cur_inc == 0 and cur_exp > 0:
        insights.append({
            'title': "No Income Recorded",
            'message': "You have expenses logged this month but zero recorded income.",
            'severity': 'warning',
            'icon': 'info'
        })

    # Insight: Savings Rate below 10%
    if cur_inc > 0:
        cur_savings = cur_inc - cur_exp
        savings_rate = (cur_savings / cur_inc) * 100
        if savings_rate < 10:
            insights.append({
                'title': "Low Savings Rate",
                'message': f"Your savings rate is currently {savings_rate:.1f}%, which is below the recommended 20% minimum.",
                'severity': 'warning',
                'icon': 'trending-down'
            })

    # Insight: Savings Improved
    if cur_inc > 0 and prev_inc > 0:
        cur_sav = cur_inc - cur_exp
        prev_sav = prev_inc - prev_exp
        if cur_sav > prev_sav and prev_sav > 0:
            diff = cur_sav - prev_sav
            insights.append({
                'title': "Savings Growth",
                'message': f"Great job! Your monthly savings increased by ₹{diff:,.2f} compared to last month.",
                'severity': 'success',
                'icon': 'trending-up'
            })

    # 3. Category specific insights (Food increase / Shopping highest)
    cur_food = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'expense' AND category = 'Food' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, cur_m, cur_y), db_path=db_path
    )
    prev_food = fetch_one(
        "SELECT SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'expense' AND category = 'Food' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, prev_m, prev_y), db_path=db_path
    )
    cf_val = float(cur_food['t']) if (cur_food and cur_food['t']) else 0.0
    pf_val = float(prev_food['t']) if (prev_food and prev_food['t']) else 0.0
    if cf_val > pf_val and pf_val > 0:
        pct = ((cf_val - pf_val) / pf_val) * 100
        insights.append({
            'title': "Food Expense Alert",
            'message': f"Food spending increased by {pct:.1f}% compared to last month.",
            'severity': 'information',
            'icon': 'shopping-bag'
        })

    # Highest expense category check
    top_cat = fetch_one(
        "SELECT category, SUM(amount) as t FROM transactions WHERE user_id = ? AND transaction_type = 'expense' AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ? GROUP BY category ORDER BY t DESC LIMIT 1",
        (user_id, cur_m, cur_y), db_path=db_path
    )
    if top_cat and top_cat['category'] == 'Shopping':
        insights.append({
            'title': "Shopping Expense Lead",
            'message': "Shopping is your highest expense category this month. Consider reviewing non-essential purchases.",
            'severity': 'information',
            'icon': 'shopping-cart'
        })

    # 4. Savings Goal completion proximity
    goals = get_user_savings_goals(user_id, db_path=db_path)
    for g in goals:
        if g['status'] == 'active' and g['progress_percentage'] >= 80:
            insights.append({
                'title': f"Goal Almost Complete: {g['goal_name']}",
                'message': f"You are at {g['progress_percentage']:.1f}% of your target! Only ₹{g['remaining_amount']:,.2f} remaining.",
                'severity': 'success',
                'icon': 'award'
            })

    # 5. Inactivity check
    tx_count = fetch_one(
        "SELECT COUNT(*) as c FROM transactions WHERE user_id = ? AND CAST(strftime('%m', transaction_date) AS INTEGER) = ? AND CAST(strftime('%Y', transaction_date) AS INTEGER) = ?",
        (user_id, cur_m, cur_y), db_path=db_path
    )
    if tx_count and tx_count['c'] == 0:
        insights.append({
            'title': "Recent Activity Warning",
            'message': "You haven't logged any transactions this month. Log daily expenses to keep insights accurate.",
            'severity': 'warning',
            'icon': 'clock'
        })

    # Fallback default positive insight if list is empty
    if not insights:
        insights.append({
            'title': "Financial Tracking Active",
            'message': "Your financial dashboard is ready. Continue adding transactions to receive custom smart insights.",
            'severity': 'success',
            'icon': 'check-circle'
        })

    # Return maximum of 5 insights
    return insights[:5]
