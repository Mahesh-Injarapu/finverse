from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from routes.auth_routes import login_required
from services.transaction_service import get_user_transactions
from services.budget_service import get_user_budgets_with_usage
from services.savings_goal_service import (
    get_user_savings_goals, add_savings_goal, update_savings_goal,
    contribute_to_goal, delete_savings_goal
)
from services.report_service import get_monthly_report, calculate_financial_health_score, get_six_month_trend
from services.insights_service import generate_smart_insights

dashboard_bp = Blueprint('dashboard', __name__)


def get_greeting():
    """Return greeting based on local time."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good Morning"
    elif hour < 17:
        return "Good Afternoon"
    else:
        return "Good Evening"


@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    """Render main financial dashboard."""
    user_id = session['user_id']
    now = datetime.now()

    monthly_data = get_monthly_report(user_id, now.month, now.year)
    health_score = calculate_financial_health_score(user_id, now.month, now.year)
    recent_transactions = get_user_transactions(user_id, limit=5)
    budgets = get_user_budgets_with_usage(user_id, now.month, now.year)
    goals = get_user_savings_goals(user_id)
    insights = generate_smart_insights(user_id)
    greeting = get_greeting()

    return render_template(
        'dashboard.html',
        greeting=greeting,
        monthly=monthly_data,
        health=health_score,
        recent_transactions=recent_transactions,
        budgets=budgets,
        goals=goals,
        insights=insights
    )


@dashboard_bp.route('/api/dashboard/summary')
@login_required
def api_dashboard_summary():
    """API endpoint for dashboard metrics and chart payloads."""
    user_id = session['user_id']
    now = datetime.now()

    monthly_data = get_monthly_report(user_id, now.month, now.year)
    health_score = calculate_financial_health_score(user_id, now.month, now.year)
    trend = get_six_month_trend(user_id)
    insights = generate_smart_insights(user_id)

    return jsonify({
        'status': 'success',
        'monthly': monthly_data,
        'health': health_score,
        'trend': trend,
        'insights': insights
    })


# ----------------------------------------------------
# Savings Goals Routes
# ----------------------------------------------------

@dashboard_bp.route('/goals')
@login_required
def goals():
    """Render savings goals management page."""
    user_id = session['user_id']
    goals_list = get_user_savings_goals(user_id)
    return render_template('goals.html', goals=goals_list)


@dashboard_bp.route('/goals/add', methods=['POST'])
@login_required
def add_goal():
    """Add a new savings goal."""
    user_id = session['user_id']
    goal_name = request.form.get('goal_name')
    target_amount = request.form.get('target_amount')
    saved_amount = request.form.get('saved_amount', 0.0)
    target_date = request.form.get('target_date')

    success, msg, _ = add_savings_goal(user_id, goal_name, target_amount, saved_amount, target_date)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('dashboard.goals'))


@dashboard_bp.route('/goals/<int:goal_id>/edit', methods=['POST'])
@login_required
def edit_goal(goal_id):
    """Edit existing savings goal."""
    user_id = session['user_id']
    goal_name = request.form.get('goal_name')
    target_amount = request.form.get('target_amount')
    target_date = request.form.get('target_date')

    success, msg, _ = update_savings_goal(goal_id, user_id, goal_name, target_amount, target_date)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('dashboard.goals'))


@dashboard_bp.route('/goals/<int:goal_id>/contribute', methods=['POST'])
@login_required
def contribute_goal(goal_id):
    """Contribute money towards a savings goal."""
    user_id = session['user_id']
    amount = request.form.get('amount')

    success, msg, _ = contribute_to_goal(goal_id, user_id, amount)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('dashboard.goals'))


@dashboard_bp.route('/goals/<int:goal_id>/delete', methods=['POST'])
@login_required
def delete_goal(goal_id):
    """Delete a savings goal."""
    user_id = session['user_id']
    success, msg = delete_savings_goal(goal_id, user_id)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('dashboard.goals'))
