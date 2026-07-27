from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from routes.auth_routes import login_required
from services.budget_service import (
    get_user_budgets_with_usage, add_budget, update_budget, delete_budget
)
from services.transaction_service import EXPENSE_CATEGORIES

budget_bp = Blueprint('budget', __name__)


@budget_bp.route('/budgets')
@login_required
def list_budgets():
    """List monthly budgets with spend calculations."""
    user_id = session['user_id']
    now = datetime.now()

    month = request.args.get('month', type=int, default=now.month)
    year = request.args.get('year', type=int, default=now.year)

    budgets = get_user_budgets_with_usage(user_id, month, year)

    return render_template(
        'budgets.html',
        budgets=budgets,
        expense_categories=EXPENSE_CATEGORIES,
        selected_month=month,
        selected_year=year
    )


@budget_bp.route('/budgets/add', methods=['POST'])
@login_required
def add():
    """Create a new category budget."""
    user_id = session['user_id']
    category = request.form.get('category')
    amount = request.form.get('amount')
    month = request.form.get('month')
    year = request.form.get('year')

    success, msg, _ = add_budget(user_id, category, amount, month, year)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('budget.list_budgets', month=month, year=year))


@budget_bp.route('/budgets/<int:budget_id>/edit', methods=['POST'])
@login_required
def edit(budget_id):
    """Update existing category budget."""
    user_id = session['user_id']
    category = request.form.get('category')
    amount = request.form.get('amount')
    month = request.form.get('month')
    year = request.form.get('year')

    success, msg, _ = update_budget(budget_id, user_id, category, amount, month, year)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('budget.list_budgets', month=month, year=year))


@budget_bp.route('/budgets/<int:budget_id>/delete', methods=['POST'])
@login_required
def delete(budget_id):
    """Delete a category budget."""
    user_id = session['user_id']
    month = request.form.get('month')
    year = request.form.get('year')

    success, msg = delete_budget(budget_id, user_id)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('budget.list_budgets', month=month, year=year))
