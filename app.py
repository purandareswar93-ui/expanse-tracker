"""
SpendSmart — Personal Finance Tracker
Full-stack Flask application with SQLite, authentication, and admin panel.
Inspired by Spendee.com
"""

import os
import sqlite3
import secrets
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, g
)
from werkzeug.security import generate_password_hash, check_password_hash

# ── App Configuration ──────────────────────────────────────
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
app.permanent_session_lifetime = timedelta(days=7)

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spendsmart.db')


# ── Database Connection ────────────────────────────────────
def get_db():
    """Get database connection for current request."""
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    """Close database connection at end of request."""
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    """Initialize database with schema."""
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA foreign_keys=ON")

    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            currency TEXT DEFAULT 'USD',
            avatar_color TEXT DEFAULT '#6C5CE7',
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            icon TEXT DEFAULT '📦',
            color TEXT DEFAULT '#90A4AE',
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            user_id INTEGER,
            is_default INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT DEFAULT 'cash',
            initial_balance REAL DEFAULT 0,
            balance REAL DEFAULT 0,
            color_index INTEGER DEFAULT 0,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            category_id INTEGER,
            wallet_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            note TEXT,
            date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
            FOREIGN KEY (wallet_id) REFERENCES wallets(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount_limit REAL NOT NULL,
            period TEXT DEFAULT 'monthly' CHECK(period IN ('weekly', 'monthly', 'yearly')),
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions(user_id);
        CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
        CREATE INDEX IF NOT EXISTS idx_transactions_wallet ON transactions(wallet_id);
        CREATE INDEX IF NOT EXISTS idx_wallets_user ON wallets(user_id);
        CREATE INDEX IF NOT EXISTS idx_budgets_user ON budgets(user_id);
    ''')

    # Seed default categories if empty
    cursor = db.execute("SELECT COUNT(*) FROM categories WHERE is_default = 1")
    if cursor.fetchone()[0] == 0:
        expense_cats = [
            ('Food & Dining', '🍔', '#E74C3C', 'expense'),
            ('Transportation', '🚗', '#3498DB', 'expense'),
            ('Shopping', '🛍️', '#9B59B6', 'expense'),
            ('Entertainment', '🎬', '#E91E63', 'expense'),
            ('Bills & Utilities', '💡', '#F39C12', 'expense'),
            ('Health & Fitness', '💊', '#2ECC71', 'expense'),
            ('Education', '📚', '#6C5CE7', 'expense'),
            ('Travel', '✈️', '#00BCD4', 'expense'),
            ('Groceries', '🛒', '#FF9800', 'expense'),
            ('Rent & Housing', '🏠', '#795548', 'expense'),
            ('Subscriptions', '📱', '#607D8B', 'expense'),
            ('Personal Care', '💅', '#FF5722', 'expense'),
            ('Gifts', '🎁', '#E040FB', 'expense'),
            ('Other', '📦', '#90A4AE', 'expense'),
        ]
        income_cats = [
            ('Salary', '💰', '#2ECC71', 'income'),
            ('Freelance', '💻', '#3498DB', 'income'),
            ('Investment', '📈', '#9B59B6', 'income'),
            ('Business', '🏢', '#F39C12', 'income'),
            ('Rental Income', '🏘️', '#E91E63', 'income'),
            ('Other Income', '💵', '#00BCD4', 'income'),
        ]
        for name, icon, color, cat_type in expense_cats + income_cats:
            db.execute(
                "INSERT INTO categories (name, icon, color, type, is_default) VALUES (?, ?, ?, ?, 1)",
                (name, icon, color, cat_type)
            )

    # Create default admin if none exists
    cursor = db.execute("SELECT COUNT(*) FROM users WHERE role = 'admin'")
    if cursor.fetchone()[0] == 0:
        db.execute(
            "INSERT INTO users (name, email, password, role, avatar_color) VALUES (?, ?, ?, ?, ?)",
            ('Admin', 'admin@spendsmart.com', generate_password_hash('admin123'), 'admin', '#E74C3C')
        )

    db.commit()
    db.close()


# ── Auth Decorators ────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('login'))
        db = get_db()
        user = db.execute("SELECT role FROM users WHERE id = ?", (session['user_id'],)).fetchone()
        if not user or user['role'] != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated


# ── Context Processor ──────────────────────────────────────
@app.context_processor
def inject_user():
    """Make current user available in all templates."""
    user = None
    if 'user_id' in session:
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    return dict(current_user=user)


# ── Utility Functions ──────────────────────────────────────
def get_categories(cat_type=None):
    db = get_db()
    if cat_type:
        return db.execute(
            "SELECT * FROM categories WHERE is_default = 1 AND type = ? ORDER BY name",
            (cat_type,)
        ).fetchall()
    return db.execute(
        "SELECT * FROM categories WHERE is_default = 1 ORDER BY type, name"
    ).fetchall()


def recalculate_wallet_balance(wallet_id):
    db = get_db()
    wallet = db.execute("SELECT initial_balance FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
    if not wallet:
        return
    result = db.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) as total_income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) as total_expense
        FROM transactions WHERE wallet_id = ?
    """, (wallet_id,)).fetchone()
    new_balance = wallet['initial_balance'] + result['total_income'] - result['total_expense']
    db.execute("UPDATE wallets SET balance = ? WHERE id = ?", (new_balance, wallet_id))
    db.commit()


def format_currency(amount, currency='USD'):
    symbols = {
        'USD': '$', 'EUR': '€', 'GBP': '£', 'INR': '₹', 'JPY': '¥',
        'CAD': 'C$', 'AUD': 'A$', 'CHF': 'CHF ', 'CNY': '¥', 'BRL': 'R$'
    }
    symbol = symbols.get(currency, currency + ' ')
    return f"{symbol}{abs(amount):,.2f}"


app.jinja_env.globals.update(format_currency=format_currency)


# ══════════════════════════════════════════════════════════
#   PUBLIC ROUTES
# ══════════════════════════════════════════════════════════

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        errors = []
        if not name:
            errors.append('Full name is required.')
        if not email or '@' not in email:
            errors.append('A valid email is required.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if password != confirm:
            errors.append('Passwords do not match.')

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            errors.append('This email is already registered.')

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('register.html', name=name, email=email)

        colors = ['#6C5CE7', '#00B894', '#0984E3', '#E17055', '#FDCB6E', '#E91E63', '#00CEC9']
        avatar_color = colors[hash(email) % len(colors)]

        db.execute(
            "INSERT INTO users (name, email, password, avatar_color) VALUES (?, ?, ?, ?)",
            (name, email, generate_password_hash(password), avatar_color)
        )
        user_id = db.execute("SELECT last_insert_rowid()").fetchone()[0]
        db.execute(
            "INSERT INTO wallets (name, type, initial_balance, balance, user_id) VALUES (?, ?, ?, ?, ?)",
            ('Main Wallet', 'cash', 0, 0, user_id)
        )
        db.commit()

        session['user_id'] = user_id
        session.permanent = True
        flash(f'Welcome to SpendSmart, {name}! 🎉', 'success')
        return redirect(url_for('dashboard'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if user and check_password_hash(user['password'], password):
            if not user['is_active']:
                flash('Your account has been deactivated. Please contact support.', 'danger')
                return render_template('login.html', email=email)

            session['user_id'] = user['id']
            session.permanent = True
            db.execute("UPDATE users SET last_login = ? WHERE id = ?",
                       (datetime.now().isoformat(), user['id']))
            db.commit()

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            flash(f'Welcome back, {user["name"]}! 👋', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'danger')
            return render_template('login.html', email=email)

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('home'))


# ══════════════════════════════════════════════════════════
#   DASHBOARD
# ══════════════════════════════════════════════════════════

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    user_id = session['user_id']
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    now = datetime.now()
    month_start = now.replace(day=1).strftime('%Y-%m-%d')
    month_end = (now.replace(day=1) + timedelta(days=32)).replace(day=1).strftime('%Y-%m-%d')

    wallets = db.execute("SELECT * FROM wallets WHERE user_id = ?", (user_id,)).fetchall()
    total_balance = sum(w['balance'] for w in wallets)

    monthly = db.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as income,
            COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as expenses
        FROM transactions
        WHERE user_id = ? AND date >= ? AND date < ?
    """, (user_id, month_start, month_end)).fetchone()

    category_data = db.execute("""
        SELECT c.name, c.icon, c.color, SUM(t.amount) as total, COUNT(*) as count
        FROM transactions t
        JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ? AND t.type = 'expense' AND t.date >= ? AND t.date < ?
        GROUP BY c.id
        ORDER BY total DESC
        LIMIT 8
    """, (user_id, month_start, month_end)).fetchall()

    recent = db.execute("""
        SELECT t.*, c.name as cat_name, c.icon as cat_icon, c.color as cat_color, w.name as wallet_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ?
        ORDER BY t.date DESC, t.created_at DESC
        LIMIT 8
    """, (user_id,)).fetchall()

    trends = []
    for i in range(5, -1, -1):
        d = now - timedelta(days=30 * i)
        ms = d.replace(day=1).strftime('%Y-%m-%d')
        me = (d.replace(day=1) + timedelta(days=32)).replace(day=1).strftime('%Y-%m-%d')
        row = db.execute("""
            SELECT
                COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as income,
                COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as expenses
            FROM transactions WHERE user_id = ? AND date >= ? AND date < ?
        """, (user_id, ms, me)).fetchone()
        trends.append({'month': d.strftime('%b'), 'income': row['income'], 'expenses': row['expenses']})

    # Budget alerts
    budgets_alert = db.execute("""
        SELECT b.*, c.name as cat_name, c.icon as cat_icon, c.color as cat_color
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.user_id = ?
    """, (user_id,)).fetchall()

    budget_warnings = []
    for b in budgets_alert:
        spent_row = db.execute("""
            SELECT COALESCE(SUM(amount), 0) as spent
            FROM transactions
            WHERE user_id = ? AND category_id = ? AND type = 'expense' AND date >= ? AND date < ?
        """, (user_id, b['category_id'], month_start, month_end)).fetchone()
        pct = (spent_row['spent'] / b['amount_limit'] * 100) if b['amount_limit'] > 0 else 0
        if pct >= 80:
            budget_warnings.append({**dict(b), 'spent': spent_row['spent'], 'percentage': round(pct)})

    all_categories = get_categories()

    return render_template('dashboard.html',
                           user=dict(user) if user else None,
                           now=now,
                           total_balance=total_balance,
                           monthly_income=monthly['income'],
                           monthly_expenses=monthly['expenses'],
                           savings=monthly['income'] - monthly['expenses'],
                           category_data=[dict(r) for r in category_data],
                           all_categories=[dict(r) for r in all_categories],
                           recent_transactions=recent,
                           trends=trends,
                           wallets=wallets,
                           budget_warnings=budget_warnings)


# ══════════════════════════════════════════════════════════
#   TRANSACTIONS
# ══════════════════════════════════════════════════════════

@app.route('/transactions')
@login_required
def transactions():
    db = get_db()
    user_id = session['user_id']

    search = request.args.get('search', '')
    txn_type = request.args.get('type', '')
    wallet_id = request.args.get('wallet', '')
    category_id = request.args.get('category', '')

    query = """
        SELECT t.*, c.name as cat_name, c.icon as cat_icon, c.color as cat_color, w.name as wallet_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ?
    """
    params = [user_id]

    if search:
        query += " AND (t.note LIKE ? OR c.name LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])
    if txn_type:
        query += " AND t.type = ?"
        params.append(txn_type)
    if wallet_id:
        query += " AND t.wallet_id = ?"
        params.append(wallet_id)
    if category_id:
        query += " AND t.category_id = ?"
        params.append(category_id)

    query += " ORDER BY t.date DESC, t.created_at DESC"
    txns = db.execute(query, params).fetchall()

    wallets = db.execute("SELECT * FROM wallets WHERE user_id = ?", (user_id,)).fetchall()
    categories = get_categories()
    user = db.execute("SELECT currency FROM users WHERE id = ?", (user_id,)).fetchone()

    return render_template('transactions.html',
                           transactions=[dict(r) for r in txns],
                           wallets=[dict(r) for r in wallets],
                           categories=[dict(r) for r in categories],
                           filters={'search': search, 'type': txn_type, 'wallet': wallet_id, 'category': category_id},
                           currency=user['currency'])


@app.route('/transactions/add', methods=['POST'])
@login_required
def add_transaction():
    db = get_db()
    user_id = session['user_id']

    try:
        amount = float(request.form.get('amount', 0))
    except ValueError:
        flash('Invalid amount.', 'danger')
        return redirect(url_for('transactions'))

    txn_type = request.form.get('type', 'expense')
    category_id = request.form.get('category_id') or None
    wallet_id = request.form.get('wallet_id')
    note = request.form.get('note', '').strip()
    date = request.form.get('date', datetime.now().strftime('%Y-%m-%d'))

    if amount <= 0:
        flash('Amount must be positive.', 'danger')
        return redirect(url_for('transactions'))

    db.execute("""
        INSERT INTO transactions (amount, type, category_id, wallet_id, user_id, note, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (amount, txn_type, category_id, wallet_id, user_id, note, date))
    db.commit()
    recalculate_wallet_balance(wallet_id)

    flash('Transaction added successfully! 🎉', 'success')
    return redirect(url_for('transactions'))


@app.route('/transactions/edit/<int:txn_id>', methods=['POST'])
@login_required
def edit_transaction(txn_id):
    db = get_db()
    user_id = session['user_id']

    txn = db.execute("SELECT * FROM transactions WHERE id = ? AND user_id = ?", (txn_id, user_id)).fetchone()
    if not txn:
        flash('Transaction not found.', 'danger')
        return redirect(url_for('transactions'))

    old_wallet_id = txn['wallet_id']
    try:
        amount = float(request.form.get('amount', 0))
    except ValueError:
        flash('Invalid amount.', 'danger')
        return redirect(url_for('transactions'))

    txn_type = request.form.get('type', 'expense')
    category_id = request.form.get('category_id') or None
    wallet_id = request.form.get('wallet_id')
    note = request.form.get('note', '').strip()
    date = request.form.get('date')

    db.execute("""
        UPDATE transactions SET amount=?, type=?, category_id=?, wallet_id=?, note=?, date=?
        WHERE id=? AND user_id=?
    """, (amount, txn_type, category_id, wallet_id, note, date, txn_id, user_id))
    db.commit()

    recalculate_wallet_balance(old_wallet_id)
    if str(wallet_id) != str(old_wallet_id):
        recalculate_wallet_balance(wallet_id)

    flash('Transaction updated! ✏️', 'success')
    return redirect(url_for('transactions'))


@app.route('/transactions/delete/<int:txn_id>', methods=['POST'])
@login_required
def delete_transaction(txn_id):
    db = get_db()
    user_id = session['user_id']

    txn = db.execute("SELECT wallet_id FROM transactions WHERE id = ? AND user_id = ?", (txn_id, user_id)).fetchone()
    if txn:
        db.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (txn_id, user_id))
        db.commit()
        recalculate_wallet_balance(txn['wallet_id'])
        flash('Transaction deleted.', 'info')

    return redirect(url_for('transactions'))


# ══════════════════════════════════════════════════════════
#   WALLETS
# ══════════════════════════════════════════════════════════

@app.route('/wallets')
@login_required
def wallets():
    db = get_db()
    user_id = session['user_id']
    wallet_list = db.execute("SELECT * FROM wallets WHERE user_id = ? ORDER BY created_at", (user_id,)).fetchall()
    total = sum(w['balance'] for w in wallet_list)
    user = db.execute("SELECT currency FROM users WHERE id = ?", (user_id,)).fetchone()
    return render_template('wallets.html', wallets=[dict(r) for r in wallet_list], total_balance=total, currency=user['currency'])


@app.route('/wallets/add', methods=['POST'])
@login_required
def add_wallet():
    db = get_db()
    name = request.form.get('name', '').strip()
    w_type = request.form.get('type', 'cash')
    try:
        balance = float(request.form.get('initial_balance', 0))
    except ValueError:
        balance = 0
    color_index = int(request.form.get('color_index', 0))

    if not name:
        flash('Wallet name is required.', 'danger')
        return redirect(url_for('wallets'))

    db.execute(
        "INSERT INTO wallets (name, type, initial_balance, balance, color_index, user_id) VALUES (?,?,?,?,?,?)",
        (name, w_type, balance, balance, color_index, session['user_id'])
    )
    db.commit()
    flash('Wallet created! 💳', 'success')
    return redirect(url_for('wallets'))


@app.route('/wallets/delete/<int:wallet_id>', methods=['POST'])
@login_required
def delete_wallet(wallet_id):
    db = get_db()
    db.execute("DELETE FROM wallets WHERE id = ? AND user_id = ?", (wallet_id, session['user_id']))
    db.commit()
    flash('Wallet deleted.', 'info')
    return redirect(url_for('wallets'))


# ══════════════════════════════════════════════════════════
#   BUDGETS
# ══════════════════════════════════════════════════════════

@app.route('/budgets')
@login_required
def budgets():
    db = get_db()
    user_id = session['user_id']
    now = datetime.now()
    month_start = now.replace(day=1).strftime('%Y-%m-%d')
    month_end = (now.replace(day=1) + timedelta(days=32)).replace(day=1).strftime('%Y-%m-%d')

    budget_list = db.execute("""
        SELECT b.*, c.name as cat_name, c.icon as cat_icon, c.color as cat_color
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        WHERE b.user_id = ?
    """, (user_id,)).fetchall()

    enriched = []
    for b in budget_list:
        spent_row = db.execute("""
            SELECT COALESCE(SUM(amount), 0) as spent
            FROM transactions
            WHERE user_id = ? AND category_id = ? AND type = 'expense' AND date >= ? AND date < ?
        """, (user_id, b['category_id'], month_start, month_end)).fetchone()
        spent = spent_row['spent']
        pct = min(round((spent / b['amount_limit']) * 100), 100) if b['amount_limit'] > 0 else 0
        bar_color = 'danger' if pct >= 90 else ('warning' if pct >= 70 else 'success')
        enriched.append({
            **dict(b),
            'spent': spent,
            'remaining': max(b['amount_limit'] - spent, 0),
            'percentage': pct,
            'bar_color': bar_color
        })

    categories = get_categories('expense')
    user = db.execute("SELECT currency FROM users WHERE id = ?", (user_id,)).fetchone()
    return render_template('budgets.html', budgets=enriched, categories=[dict(r) for r in categories], currency=user['currency'])


@app.route('/budgets/add', methods=['POST'])
@login_required
def add_budget():
    db = get_db()
    category_id = request.form.get('category_id')
    try:
        limit = float(request.form.get('amount_limit', 0))
    except ValueError:
        limit = 0
    period = request.form.get('period', 'monthly')

    if limit <= 0:
        flash('Budget limit must be positive.', 'danger')
        return redirect(url_for('budgets'))

    db.execute(
        "INSERT INTO budgets (category_id, amount_limit, period, user_id) VALUES (?,?,?,?)",
        (category_id, limit, period, session['user_id'])
    )
    db.commit()
    flash('Budget created! 🎯', 'success')
    return redirect(url_for('budgets'))


@app.route('/budgets/delete/<int:budget_id>', methods=['POST'])
@login_required
def delete_budget(budget_id):
    db = get_db()
    db.execute("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, session['user_id']))
    db.commit()
    flash('Budget deleted.', 'info')
    return redirect(url_for('budgets'))


# ══════════════════════════════════════════════════════════
#   ANALYTICS
# ══════════════════════════════════════════════════════════

@app.route('/analytics')
@login_required
def analytics():
    db = get_db()
    user_id = session['user_id']
    period = request.args.get('period', 'month')
    now = datetime.now()

    if period == 'week':
        start = (now - timedelta(days=now.weekday())).strftime('%Y-%m-%d')
    elif period == 'year':
        start = now.replace(month=1, day=1).strftime('%Y-%m-%d')
    else:
        start = now.replace(day=1).strftime('%Y-%m-%d')

    summary = db.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as income,
            COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as expenses
        FROM transactions WHERE user_id = ? AND date >= ?
    """, (user_id, start)).fetchone()

    breakdown = db.execute("""
        SELECT c.name, c.icon, c.color, SUM(t.amount) as total, COUNT(*) as count
        FROM transactions t JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ? AND t.type = 'expense' AND t.date >= ?
        GROUP BY c.id ORDER BY total DESC
    """, (user_id, start)).fetchall()

    trends = []
    for i in range(5, -1, -1):
        d = now - timedelta(days=30 * i)
        ms = d.replace(day=1).strftime('%Y-%m-%d')
        me = (d.replace(day=1) + timedelta(days=32)).replace(day=1).strftime('%Y-%m-%d')
        row = db.execute("""
            SELECT
                COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as income,
                COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as expenses
            FROM transactions WHERE user_id = ? AND date >= ? AND date < ?
        """, (user_id, ms, me)).fetchone()
        trends.append({'month': d.strftime('%b'), 'income': row['income'], 'expenses': row['expenses']})

    user = db.execute("SELECT currency FROM users WHERE id = ?", (user_id,)).fetchone()
    return render_template('analytics.html',
                           income=summary['income'],
                           expenses=summary['expenses'],
                           savings=summary['income'] - summary['expenses'],
                           breakdown=[dict(r) for r in breakdown],
                           trends=trends,
                           period=period,
                           currency=user['currency'])


# ══════════════════════════════════════════════════════════
#   SETTINGS
# ══════════════════════════════════════════════════════════

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    db = get_db()
    user_id = session['user_id']

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'profile':
            name = request.form.get('name', '').strip()
            currency = request.form.get('currency', 'USD')
            if name:
                db.execute("UPDATE users SET name=?, currency=? WHERE id=?", (name, currency, user_id))
                db.commit()
                flash('Profile updated successfully! ✏️', 'success')
        elif action == 'password':
            current = request.form.get('current_password', '')
            new_pass = request.form.get('new_password', '')
            user = db.execute("SELECT password FROM users WHERE id = ?", (user_id,)).fetchone()
            if not check_password_hash(user['password'], current):
                flash('Current password is incorrect.', 'danger')
            elif len(new_pass) < 6:
                flash('New password must be at least 6 characters.', 'danger')
            else:
                db.execute("UPDATE users SET password = ? WHERE id = ?",
                           (generate_password_hash(new_pass), user_id))
                db.commit()
                flash('Password changed successfully! 🔒', 'success')
        elif action == 'reset':
            db.execute("DELETE FROM transactions WHERE user_id = ?", (user_id,))
            db.execute("DELETE FROM budgets WHERE user_id = ?", (user_id,))
            wallet_list = db.execute("SELECT id, initial_balance FROM wallets WHERE user_id = ?", (user_id,)).fetchall()
            for w in wallet_list:
                db.execute("UPDATE wallets SET balance = initial_balance WHERE id = ?", (w['id'],))
            db.commit()
            flash('All transaction data has been reset.', 'info')

        return redirect(url_for('settings'))

    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    categories = get_categories()
    return render_template('settings.html', user=user, categories=categories)


# ══════════════════════════════════════════════════════════
#   ADMIN PANEL
# ══════════════════════════════════════════════════════════

@app.route('/admin')
@admin_required
def admin_dashboard():
    db = get_db()

    total_users = db.execute("SELECT COUNT(*) as c FROM users WHERE role = 'user'").fetchone()['c']
    total_txns = db.execute("SELECT COUNT(*) as c FROM transactions").fetchone()['c']
    total_amount = db.execute("SELECT COALESCE(SUM(amount), 0) as s FROM transactions WHERE type='expense'").fetchone()['s']
    total_income = db.execute("SELECT COALESCE(SUM(amount), 0) as s FROM transactions WHERE type='income'").fetchone()['s']
    active_users = db.execute(
        "SELECT COUNT(*) as c FROM users WHERE role='user' AND is_active=1"
    ).fetchone()['c']

    recent_users = db.execute("""
        SELECT * FROM users WHERE role = 'user' ORDER BY created_at DESC LIMIT 10
    """).fetchall()

    top_users = db.execute("""
        SELECT u.id, u.name, u.email, u.avatar_color, u.created_at, u.is_active,
               COUNT(t.id) as txn_count,
               COALESCE(SUM(CASE WHEN t.type='expense' THEN t.amount END), 0) as total_spent
        FROM users u
        LEFT JOIN transactions t ON u.id = t.user_id
        WHERE u.role = 'user'
        GROUP BY u.id
        ORDER BY txn_count DESC
        LIMIT 10
    """).fetchall()

    reg_trend = db.execute("""
        SELECT DATE(created_at) as reg_date, COUNT(*) as count
        FROM users WHERE role = 'user' AND created_at >= DATE('now', '-30 days')
        GROUP BY DATE(created_at) ORDER BY reg_date
    """).fetchall()

    global_categories = db.execute("""
        SELECT c.name, c.icon, c.color, SUM(t.amount) as total
        FROM transactions t JOIN categories c ON t.category_id = c.id
        WHERE t.type = 'expense'
        GROUP BY c.id ORDER BY total DESC LIMIT 8
    """).fetchall()

    return render_template('admin/dashboard.html',
                           total_users=total_users,
                           total_txns=total_txns,
                           total_amount=total_amount,
                           total_income=total_income,
                           active_users=active_users,
                           recent_users=recent_users,
                           top_users=top_users,
                           reg_trend=[dict(r) for r in reg_trend],
                           global_categories=global_categories)


@app.route('/admin/users')
@admin_required
def admin_users():
    db = get_db()
    search = request.args.get('search', '')

    query = """
        SELECT u.*, COUNT(t.id) as txn_count,
               COALESCE(SUM(CASE WHEN t.type='expense' THEN t.amount END), 0) as total_spent,
               COALESCE(SUM(CASE WHEN t.type='income' THEN t.amount END), 0) as total_income
        FROM users u
        LEFT JOIN transactions t ON u.id = t.user_id
        WHERE u.role = 'user'
    """
    params = []
    if search:
        query += " AND (u.name LIKE ? OR u.email LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    query += " GROUP BY u.id ORDER BY u.created_at DESC"
    users = db.execute(query, params).fetchall()
    return render_template('admin/users.html', users=[dict(r) for r in users], search=search)


@app.route('/admin/users/<int:uid>/toggle', methods=['POST'])
@admin_required
def admin_toggle_user(uid):
    db = get_db()
    user = db.execute("SELECT is_active FROM users WHERE id = ? AND role = 'user'", (uid,)).fetchone()
    if user:
        new_status = 0 if user['is_active'] else 1
        db.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, uid))
        db.commit()
        status = 'activated' if new_status else 'deactivated'
        flash(f'User {status} successfully.', 'success')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:uid>/delete', methods=['POST'])
@admin_required
def admin_delete_user(uid):
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ? AND role = 'user'", (uid,))
    db.commit()
    flash('User deleted permanently.', 'info')
    return redirect(url_for('admin_users'))


@app.route('/admin/users/<int:uid>')
@admin_required
def admin_user_detail(uid):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin_users'))

    txns = db.execute("""
        SELECT t.*, c.name as cat_name, c.icon as cat_icon, c.color as cat_color, w.name as wallet_name
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        LEFT JOIN wallets w ON t.wallet_id = w.id
        WHERE t.user_id = ?
        ORDER BY t.date DESC LIMIT 20
    """, (uid,)).fetchall()

    wallets_list = db.execute("SELECT * FROM wallets WHERE user_id = ?", (uid,)).fetchall()

    summary = db.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as income,
            COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as expenses,
            COUNT(*) as txn_count
        FROM transactions WHERE user_id = ?
    """, (uid,)).fetchone()

    return render_template('admin/user_detail.html',
                           user=dict(user) if user else None,
                           txns=[dict(r) for r in txns],
                           wallets=[dict(r) for r in wallets_list],
                           summary=dict(summary) if summary else None)


@app.route('/admin/analytics')
@admin_required
def admin_analytics():
    db = get_db()

    stats = db.execute("""
        SELECT
            COUNT(DISTINCT user_id) as active_spenders,
            COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as total_expenses,
            COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as total_income,
            COUNT(*) as total_txns,
            COALESCE(AVG(CASE WHEN type='expense' THEN amount END), 0) as avg_expense
        FROM transactions
    """).fetchone()

    monthly_activity = db.execute("""
        SELECT strftime('%Y-%m', date) as month,
               COUNT(*) as txn_count,
               COUNT(DISTINCT user_id) as user_count,
               COALESCE(SUM(CASE WHEN type='expense' THEN amount END), 0) as total_expenses,
               COALESCE(SUM(CASE WHEN type='income' THEN amount END), 0) as total_income
        FROM transactions
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month DESC LIMIT 12
    """).fetchall()

    top_categories = db.execute("""
        SELECT c.name, c.icon, c.color, SUM(t.amount) as total, COUNT(*) as count
        FROM transactions t JOIN categories c ON t.category_id = c.id
        WHERE t.type = 'expense'
        GROUP BY c.id ORDER BY total DESC LIMIT 10
    """).fetchall()

    return render_template('admin/analytics.html',
                           stats=stats,
                           monthly_activity=[dict(r) for r in monthly_activity],
                           top_categories=[dict(r) for r in top_categories])


# ── Run ────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    print("\n" + "="*55)
    print("  SpendSmart is running!")
    print("  URL: http://localhost:5000")
    print("  Admin Credentials: admin@spendsmart.com / admin123")
    print("="*55 + "\n")
    app.run(debug=True, port=5000)
