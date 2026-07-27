from datetime import datetime
from flask import Blueprint, render_template, request, Response, session, jsonify
from routes.auth_routes import login_required
from services.report_service import (
    get_monthly_report, get_yearly_report, generate_transactions_csv, get_six_month_trend
)
from services.transaction_service import get_user_transactions

report_bp = Blueprint('report', __name__)


@report_bp.route('/reports')
@login_required
def reports():
    """Main reports view rendering monthly and yearly statistics."""
    user_id = session['user_id']
    now = datetime.now()

    month = request.args.get('month', type=int, default=now.month)
    year = request.args.get('year', type=int, default=now.year)
    view_type = request.args.get('view', default='monthly').strip()

    monthly_data = get_monthly_report(user_id, month, year)
    yearly_data = get_yearly_report(user_id, year)

    return render_template(
        'reports.html',
        view_type=view_type,
        monthly=monthly_data,
        yearly=yearly_data,
        selected_month=month,
        selected_year=year
    )


@report_bp.route('/reports/export/csv')
@login_required
def export_csv():
    """Generate and download filtered transactions as CSV."""
    user_id = session['user_id']

    search = request.args.get('search', '').strip()
    tx_type = request.args.get('type', '').strip()
    category = request.args.get('category', '').strip()
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)

    transactions = get_user_transactions(
        user_id,
        search=search if search else None,
        tx_type=tx_type if tx_type else None,
        category=category if category else None,
        month=month,
        year=year
    )

    csv_data = generate_transactions_csv(transactions)
    filename = f"finverse_transactions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename={filename}"}
    )


@report_bp.route('/api/reports/category-expenses')
@login_required
def api_category_expenses():
    """API endpoint for Chart.js doughnut chart of expense distribution."""
    user_id = session['user_id']
    now = datetime.now()
    month = request.args.get('month', type=int, default=now.month)
    year = request.args.get('year', type=int, default=now.year)

    monthly_data = get_monthly_report(user_id, month, year)
    return jsonify({
        'status': 'success',
        'categories': monthly_data['category_expenses']
    })


@report_bp.route('/api/reports/monthly-trend')
@login_required
def api_monthly_trend():
    """API endpoint for Chart.js 6-month income vs expense trend."""
    user_id = session['user_id']
    trend = get_six_month_trend(user_id)
    return jsonify({
        'status': 'success',
        'trend': trend
    })
