import sys
import getpass
from datetime import datetime
from database.database import init_db
from services.auth_service import register_user, authenticate_user
from services.transaction_service import (
    add_transaction, get_user_transactions, get_transaction_by_id,
    update_transaction, delete_transaction, INCOME_CATEGORIES, EXPENSE_CATEGORIES, PAYMENT_METHODS
)
from services.budget_service import add_budget, get_user_budgets_with_usage
from services.savings_goal_service import add_savings_goal, get_user_savings_goals, contribute_to_goal
from services.report_service import get_monthly_report, get_yearly_report, calculate_financial_health_score
from services.backup_service import create_database_backup, list_database_backups, restore_database_backup


def format_inr(val):
    """Format floating point numbers as INR currency."""
    return f"₹{val:,.2f}"


def print_table(headers, rows):
    """Print clean ASCII table for terminal display."""
    if not rows:
        print("  (No records found)")
        return

    str_rows = [[str(cell) for cell in row] for row in rows]
    col_widths = [len(h) for h in headers]
    
    for row in str_rows:
        for idx, cell in enumerate(row):
            col_widths[idx] = max(col_widths[idx], len(cell))

    header_str = " | ".join(headers[i].ljust(col_widths[i]) for i in range(len(headers)))
    divider = "-+-".join("-" * col_widths[i] for i in range(len(headers)))

    print(header_str)
    print(divider)
    for row in str_rows:
        print(" | ".join(row[i].ljust(col_widths[i]) for i in range(len(row))))


class FinVerseCLI:
    """Interactive CLI Controller using shared business services."""

    def __init__(self):
        self.current_user = None

    def start(self):
        init_db()
        print("\n" + "=" * 48)
        print("        FINVERSE 3D - CLI EDITION")
        print("=" * 48)

        while True:
            try:
                if not self.current_user:
                    self.unauthenticated_menu()
                else:
                    self.authenticated_menu()
            except KeyboardInterrupt:
                print("\n\nExiting FinVerse 3D CLI. Goodbye!")
                sys.exit(0)
            except Exception as e:
                print(f"\n[Error] An unexpected error occurred: {e}\n")

    def unauthenticated_menu(self):
        print("\n1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("\nSelect option (1-3): ").strip()
        if choice == '1':
            self.register()
        elif choice == '2':
            self.login()
        elif choice == '3':
            print("Goodbye!")
            sys.exit(0)
        else:
            print("[!] Invalid option. Please enter 1, 2, or 3.")

    def register(self):
        print("\n--- User Registration ---")
        full_name = input("Full Name: ").strip()
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = getpass.getpass("Password: ")
        confirm_password = getpass.getpass("Confirm Password: ")

        success, msg, _ = register_user(full_name, username, email, password, confirm_password)
        if success:
            print(f"\n[Success] {msg}")
        else:
            print(f"\n[Error] {msg}")

    def login(self):
        print("\n--- User Login ---")
        username_or_email = input("Username or Email: ").strip()
        password = getpass.getpass("Password: ")

        success, msg, user = authenticate_user(username_or_email, password)
        if success:
            self.current_user = user
            print(f"\n[Success] Welcome back, {user['full_name']}!")
        else:
            print(f"\n[Error] {msg}")

    def authenticated_menu(self):
        print(f"\n============================================")
        print(f" User: {self.current_user['full_name']} ({self.current_user['username']})")
        print(f"============================================")
        print("1. Dashboard Summary")
        print("2. Add Income")
        print("3. Add Expense")
        print("4. View Transactions")
        print("5. Search and Filter Transactions")
        print("6. Update Transaction")
        print("7. Delete Transaction")
        print("8. Monthly Report")
        print("9. Yearly Report")
        print("10. Set Monthly Budget")
        print("11. View Budget Status")
        print("12. Add Savings Goal")
        print("13. View Savings Goals")
        print("14. Financial Health Score")
        print("15. Create Database Backup")
        print("16. Restore Database Backup")
        print("17. Logout")

        choice = input("\nSelect option (1-17): ").strip()
        
        actions = {
            '1': self.view_dashboard_summary,
            '2': lambda: self.add_tx('income'),
            '3': lambda: self.add_tx('expense'),
            '4': self.view_all_transactions,
            '5': self.filter_transactions,
            '6': self.update_tx,
            '7': self.delete_tx,
            '8': self.monthly_report,
            '9': self.yearly_report,
            '10': self.set_budget,
            '11': self.view_budgets,
            '12': self.add_goal,
            '13': self.view_goals,
            '14': self.financial_health_score,
            '15': self.create_backup,
            '16': self.restore_backup,
            '17': self.logout
        }

        action = actions.get(choice)
        if action:
            action()
        else:
            print("[!] Invalid option. Please select 1-17.")

    def view_dashboard_summary(self):
        now = datetime.now()
        rep = get_monthly_report(self.current_user['id'], now.month, now.year)
        health = calculate_financial_health_score(self.current_user['id'], now.month, now.year)

        print("\n--- FINANCIAL DASHBOARD SUMMARY ---")
        print(f"Month: {rep['month_name']} {rep['year']}")
        print(f"Total Income  : {format_inr(rep['total_income'])}")
        print(f"Total Expenses: {format_inr(rep['total_expense'])}")
        print(f"Net Savings   : {format_inr(rep['total_savings'])} (Savings Rate: {rep['savings_rate']}%)")
        print(f"Health Score  : {health['total_score']}/100 ({health['label']})")

    def add_tx(self, tx_type):
        print(f"\n--- Add {tx_type.capitalize()} ---")
        cats = INCOME_CATEGORIES if tx_type == 'income' else EXPENSE_CATEGORIES
        print("Categories:", ", ".join(cats))
        category = input("Category: ").strip()
        
        try:
            amount = float(input("Amount (INR): "))
        except ValueError:
            print("[Error] Invalid amount input.")
            return

        print("Payment Methods:", ", ".join(PAYMENT_METHODS))
        payment_method = input("Payment Method [Cash]: ").strip() or 'Cash'
        tx_date = input(f"Date YYYY-MM-DD [{datetime.now().strftime('%Y-%m-%d')}]: ").strip() or datetime.now().strftime('%Y-%m-%d')
        description = input("Description: ").strip()

        success, msg, _ = add_transaction(
            self.current_user['id'], tx_type, amount, category, tx_date, payment_method, description
        )
        print(f"\n[{'Success' if success else 'Error'}] {msg}")

    def view_all_transactions(self):
        txs = get_user_transactions(self.current_user['id'])
        print(f"\n--- All Transactions ({len(txs)}) ---")
        rows = [
            [t['id'], t['transaction_date'], t['transaction_type'].upper(), t['category'], format_inr(t['amount']), t['payment_method'], t['description'] or '']
            for t in txs
        ]
        print_table(['ID', 'Date', 'Type', 'Category', 'Amount', 'Method', 'Description'], rows)

    def filter_transactions(self):
        print("\n--- Search & Filter Transactions ---")
        search = input("Search text (or press Enter): ").strip()
        tx_type = input("Type (income/expense or press Enter): ").strip().lower()
        
        txs = get_user_transactions(self.current_user['id'], search=search if search else None, tx_type=tx_type if tx_type else None)
        rows = [
            [t['id'], t['transaction_date'], t['transaction_type'].upper(), t['category'], format_inr(t['amount']), t['payment_method'], t['description'] or '']
            for t in txs
        ]
        print_table(['ID', 'Date', 'Type', 'Category', 'Amount', 'Method', 'Description'], rows)

    def update_tx(self):
        tx_id_str = input("\nEnter Transaction ID to update: ").strip()
        if not tx_id_str.isdigit():
            print("[Error] Invalid ID.")
            return

        tx_id = int(tx_id_str)
        existing = get_transaction_by_id(tx_id, self.current_user['id'])
        if not existing:
            print("[Error] Transaction not found.")
            return

        print(f"Updating Transaction #{tx_id} (Current: {existing['category']} {format_inr(existing['amount'])})")
        tx_type = input(f"Type [{existing['transaction_type']}]: ").strip() or existing['transaction_type']
        
        amt_str = input(f"Amount [{existing['amount']}]: ").strip()
        amount = float(amt_str) if amt_str else existing['amount']
        
        category = input(f"Category [{existing['category']}]: ").strip() or existing['category']
        tx_date = input(f"Date [{existing['transaction_date']}]: ").strip() or existing['transaction_date']
        payment_method = input(f"Payment Method [{existing['payment_method']}]: ").strip() or existing['payment_method']
        description = input(f"Description [{existing['description']}]: ").strip() or existing['description']

        success, msg, _ = update_transaction(
            tx_id, self.current_user['id'], tx_type, amount, category, tx_date, payment_method, description
        )
        print(f"\n[{'Success' if success else 'Error'}] {msg}")

    def delete_tx(self):
        tx_id_str = input("\nEnter Transaction ID to delete: ").strip()
        if not tx_id_str.isdigit():
            print("[Error] Invalid ID.")
            return
        
        tx_id = int(tx_id_str)
        confirm = input(f"Are you sure you want to delete transaction #{tx_id}? (y/N): ").strip().lower()
        if confirm == 'y':
            success, msg = delete_transaction(tx_id, self.current_user['id'])
            print(f"\n[{'Success' if success else 'Error'}] {msg}")
        else:
            print("Delete cancelled.")

    def monthly_report(self):
        now = datetime.now()
        m_str = input(f"Month 1-12 [{now.month}]: ").strip() or str(now.month)
        y_str = input(f"Year [{now.year}]: ").strip() or str(now.year)
        
        rep = get_monthly_report(self.current_user['id'], int(m_str), int(y_str))
        print(f"\n--- Monthly Report: {rep['month_name']} {rep['year']} ---")
        print(f"Total Income  : {format_inr(rep['total_income'])}")
        print(f"Total Expense : {format_inr(rep['total_expense'])}")
        print(f"Total Savings : {format_inr(rep['total_savings'])} ({rep['savings_rate']}%)")
        print(f"Transactions  : {rep['transaction_count']}")
        print(f"Top Category  : {rep['highest_category']}")

    def yearly_report(self):
        now = datetime.now()
        y_str = input(f"Year [{now.year}]: ").strip() or str(now.year)
        rep = get_yearly_report(self.current_user['id'], int(y_str))

        print(f"\n--- Yearly Report: {rep['year']} ---")
        print(f"Yearly Income : {format_inr(rep['yearly_income'])}")
        print(f"Yearly Expense: {format_inr(rep['yearly_expense'])}")
        print(f"Yearly Savings: {format_inr(rep['yearly_savings'])}")
        print(f"Best Month    : {rep['best_savings_month']['month']}")

    def set_budget(self):
        now = datetime.now()
        print("\nCategories:", ", ".join(EXPENSE_CATEGORIES))
        category = input("Category: ").strip()
        amount = float(input("Amount limit (INR): "))
        month = int(input(f"Month [{now.month}]: ").strip() or now.month)
        year = int(input(f"Year [{now.year}]: ").strip() or now.year)

        success, msg, _ = add_budget(self.current_user['id'], category, amount, month, year)
        print(f"\n[{'Success' if success else 'Error'}] {msg}")

    def view_budgets(self):
        now = datetime.now()
        month = int(input(f"Month [{now.month}]: ").strip() or now.month)
        year = int(input(f"Year [{now.year}]: ").strip() or now.year)

        budgets = get_user_budgets_with_usage(self.current_user['id'], month, year)
        print(f"\n--- Budget Status for Month {month}, {year} ---")
        rows = [
            [b['category'], format_inr(b['amount']), format_inr(b['spent']), format_inr(b['remaining']), f"{b['percentage']}%", b['status']]
            for b in budgets
        ]
        print_table(['Category', 'Budget', 'Spent', 'Remaining', 'Used %', 'Status'], rows)

    def add_goal(self):
        print("\n--- Add Savings Goal ---")
        goal_name = input("Goal Name: ").strip()
        target_amount = float(input("Target Amount (INR): "))
        saved_amount = float(input("Initial Saved Amount [0]: ").strip() or 0.0)
        target_date = input("Target Date YYYY-MM-DD (Optional): ").strip() or None

        success, msg, _ = add_savings_goal(self.current_user['id'], goal_name, target_amount, saved_amount, target_date)
        print(f"\n[{'Success' if success else 'Error'}] {msg}")

    def view_goals(self):
        goals = get_user_savings_goals(self.current_user['id'])
        print(f"\n--- Savings Goals ({len(goals)}) ---")
        rows = [
            [g['id'], g['goal_name'], format_inr(g['saved_amount']), format_inr(g['target_amount']), f"{g['progress_percentage']}%", g['status'].upper()]
            for g in goals
        ]
        print_table(['ID', 'Goal Name', 'Saved', 'Target', 'Progress', 'Status'], rows)

        contrib_choice = input("\nWould you like to contribute to a goal? (y/N): ").strip().lower()
        if contrib_choice == 'y':
            g_id = int(input("Goal ID: "))
            amt = float(input("Contribution Amount (INR): "))
            s, m, _ = contribute_to_goal(g_id, self.current_user['id'], amt)
            print(f"\n[{'Success' if s else 'Error'}] {m}")

    def financial_health_score(self):
        now = datetime.now()
        h = calculate_financial_health_score(self.current_user['id'], now.month, now.year)
        print(f"\n--- Financial Health Score: {h['total_score']}/100 ({h['label']}) ---")
        print(f"Savings Score   : {h['breakdown']['savings_score']}/40 (Savings Rate: {h['breakdown']['savings_rate']}%)")
        print(f"Budget Score    : {h['breakdown']['budget_score']}/30 (Exceeded: {h['breakdown']['exceeded_budgets_count']})")
        print(f"Stability Score : {h['breakdown']['stability_score']}/20")
        print(f"Activity Score  : {h['breakdown']['activity_score']}/10 ({h['breakdown']['transaction_count']} txs)")

    def create_backup(self):
        success, msg, _ = create_database_backup()
        print(f"\n[{'Success' if success else 'Error'}] {msg}")

    def restore_backup(self):
        backups = list_database_backups()
        if not backups:
            print("\n[!] No backups available.")
            return

        print("\n--- Available Backups ---")
        for idx, b in enumerate(backups, 1):
            print(f"{idx}. {b['filename']} ({b['created_at']}, {b['size_formatted']})")

        choice = input("\nSelect backup number to restore (or press Enter to cancel): ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(backups):
            selected = backups[int(choice) - 1]
            confirm = input(f"Confirm restore from '{selected['filename']}'? (y/N): ").strip().lower()
            if confirm == 'y':
                success, msg = restore_database_backup(selected['filename'])
                print(f"\n[{'Success' if success else 'Error'}] {msg}")
            else:
                print("Restore cancelled.")

    def logout(self):
        print(f"\nLogged out user {self.current_user['username']}.")
        self.current_user = None


if __name__ == '__main__':
    cli = FinVerseCLI()
    cli.start()
