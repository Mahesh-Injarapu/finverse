from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from routes.auth_routes import login_required
from services.transaction_service import (
    get_user_transactions, add_transaction, get_transaction_by_id,
    update_transaction, delete_transaction, INCOME_CATEGORIES,
    EXPENSE_CATEGORIES, PAYMENT_METHODS
)

transaction_bp = Blueprint('transaction', __name__)


@transaction_bp.route('/transactions')
@login_required
def list_transactions():
    """List, search, filter, and sort user transactions."""
    user_id = session['user_id']

    search = request.args.get('search', '').strip()
    tx_type = request.args.get('type', '').strip()
    category = request.args.get('category', '').strip()
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    sort_by = request.args.get('sort_by', 'newest').strip()

    transactions = get_user_transactions(
        user_id,
        search=search if search else None,
        tx_type=tx_type if tx_type else None,
        category=category if category else None,
        month=month,
        year=year,
        sort_by=sort_by
    )

    return render_template(
        'transactions.html',
        transactions=transactions,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        search=search,
        selected_type=tx_type,
        selected_category=category,
        selected_month=month,
        selected_year=year,
        selected_sort=sort_by
    )


@transaction_bp.route('/transactions/add', methods=['GET', 'POST'])
@login_required
def add():
    """Add a new transaction."""
    user_id = session['user_id']

    if request.method == 'POST':
        tx_type = request.form.get('transaction_type')
        amount = request.form.get('amount')
        category = request.form.get('category')
        tx_date = request.form.get('transaction_date')
        payment_method = request.form.get('payment_method', 'Cash')
        description = request.form.get('description', '')

        success, msg, _ = add_transaction(
            user_id, tx_type, amount, category, tx_date, payment_method, description
        )
        if success:
            flash(msg, 'success')
            return redirect(url_for('transaction.list_transactions'))
        else:
            flash(msg, 'danger')

    return redirect(url_for('transaction.list_transactions'))


@transaction_bp.route('/transactions/<int:tx_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(tx_id):
    """Edit an existing transaction."""
    user_id = session['user_id']
    tx = get_transaction_by_id(tx_id, user_id)
    if not tx:
        flash('Transaction not found or access denied.', 'danger')
        return redirect(url_for('transaction.list_transactions'))

    if request.method == 'POST':
        tx_type = request.form.get('transaction_type')
        amount = request.form.get('amount')
        category = request.form.get('category')
        tx_date = request.form.get('transaction_date')
        payment_method = request.form.get('payment_method', 'Cash')
        description = request.form.get('description', '')

        success, msg, _ = update_transaction(
            tx_id, user_id, tx_type, amount, category, tx_date, payment_method, description
        )
        if success:
            flash(msg, 'success')
            return redirect(url_for('transaction.list_transactions'))
        else:
            flash(msg, 'danger')

    return render_template(
        'transactions.html',
        edit_tx=tx,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
        payment_methods=PAYMENT_METHODS
    )


@transaction_bp.route('/transactions/<int:tx_id>/delete', methods=['POST'])
@login_required
def delete(tx_id):
    """Delete a transaction."""
    user_id = session['user_id']
    success, msg = delete_transaction(tx_id, user_id)
    if success:
        flash(msg, 'success')
    else:
        flash(msg, 'danger')
    return redirect(url_for('transaction.list_transactions'))
