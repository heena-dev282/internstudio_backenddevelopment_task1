from flask import Flask, request, jsonify
import sqlite3
import secrets
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DB_NAME = "finance.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            token TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            date TEXT NOT NULL,
            user_id INTEGER
        )
    """)

    columns = [row["name"] for row in
               conn.execute("PRAGMA table_info(transactions)").fetchall()]

    if "user_id" not in columns:
        conn.execute("ALTER TABLE transactions ADD COLUMN user_id INTEGER")

    conn.commit()
    conn.close()


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization", "")
        if token.startswith("Bearer "):
            token = token[7:]

        conn = get_db()
        user = conn.execute(
            "SELECT id FROM users WHERE token=?", (token,)
        ).fetchone()
        conn.close()

        if not user:
            return jsonify({"error": "Please login first"}), 401

        request.user_id = user["id"]
        return func(*args, **kwargs)

    return wrapper


@app.route("/")
def home():
    return jsonify({"message": "Finance and Expense Management API is Running!"})


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password))
        )
        conn.commit()
        return jsonify({"message": "Registration successful"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already registered"}), 409
    finally:
        conn.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE email=?", (email,)
    ).fetchone()

    if not user or not check_password_hash(user["password"], password or ""):
        conn.close()
        return jsonify({"error": "Invalid email or password"}), 401

    token = secrets.token_hex(32)
    conn.execute("UPDATE users SET token=? WHERE id=?", (token, user["id"]))
    conn.commit()
    conn.close()

    return jsonify({"message": "Login successful", "token": token})


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    conn = get_db()
    conn.execute("UPDATE users SET token=NULL WHERE id=?", (request.user_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Logout successful"})


def add_transaction(transaction_type):
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    amount = data.get("amount")
    date = data.get("date")

    if not title or amount is None or not date:
        return jsonify({"error": "Title, amount and date are required"}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Amount must be greater than zero"}), 400

    conn = get_db()
    conn.execute(
        "INSERT INTO transactions (title, amount, type, date, user_id) VALUES (?, ?, ?, ?, ?)",
        (title, amount, transaction_type, date, request.user_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": transaction_type + " added successfully"}), 201


@app.route("/add-expense", methods=["POST"])
@login_required
def add_expense():
    return add_transaction("Expense")


@app.route("/add-income", methods=["POST"])
@login_required
def add_income():
    return add_transaction("Income")


@app.route("/expenses", methods=["GET"])
@login_required
def get_expenses():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE user_id=? AND type='Expense' ORDER BY date DESC",
        (request.user_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/income", methods=["GET"])
@login_required
def get_income():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE user_id=? AND type='Income' ORDER BY date DESC",
        (request.user_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/transactions", methods=["GET"])
@login_required
def get_transactions():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE user_id=? ORDER BY date DESC",
        (request.user_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/update-expense/<int:transaction_id>", methods=["PUT"])
@login_required
def update_expense(transaction_id):
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    amount = data.get("amount")
    date = data.get("date")

    if not title or amount is None or not date:
        return jsonify({"error": "Title, amount and date are required"}), 400

    try:
        amount = float(amount)
        if amount <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid amount"}), 400

    conn = get_db()
    result = conn.execute(
        """UPDATE transactions SET title=?, amount=?, date=?
           WHERE id=? AND user_id=? AND type='Expense'""",
        (title, amount, date, transaction_id, request.user_id)
    )
    conn.commit()
    conn.close()

    if result.rowcount == 0:
        return jsonify({"error": "Expense not found"}), 404

    return jsonify({"message": "Expense updated successfully"})


@app.route("/delete-expense/<int:transaction_id>", methods=["DELETE"])
@login_required
def delete_expense(transaction_id):
    conn = get_db()
    result = conn.execute(
        """DELETE FROM transactions
           WHERE id=? AND user_id=? AND type='Expense'""",
        (transaction_id, request.user_id)
    )
    conn.commit()
    conn.close()

    if result.rowcount == 0:
        return jsonify({"error": "Expense not found"}), 404

    return jsonify({"message": "Expense deleted successfully"})


@app.route("/summary", methods=["GET"])
@login_required
def summary():
    conn = get_db()
    result = conn.execute(
        """SELECT
           COALESCE(SUM(CASE WHEN type='Income' THEN amount ELSE 0 END), 0) AS income,
           COALESCE(SUM(CASE WHEN type='Expense' THEN amount ELSE 0 END), 0) AS expense
           FROM transactions WHERE user_id=?""",
        (request.user_id,)
    ).fetchone()
    conn.close()

    income = result["income"]
    expense = result["expense"]

    return jsonify({
        "total_income": income,
        "total_expense": expense,
        "balance": income - expense
    })


@app.route("/monthly-report", methods=["GET"])
@login_required
def monthly_report():
    month = request.args.get("month")

    if not month:
        return jsonify({"error": "Provide month like 2026-11"}), 400

    conn = get_db()
    rows = conn.execute(
        """SELECT type, SUM(amount) AS total
           FROM transactions
           WHERE user_id=? AND date LIKE ?
           GROUP BY type""",
        (request.user_id, month + "%")
    ).fetchall()
    conn.close()

    report = {"month": month, "income": 0, "expense": 0}
    for row in rows:
        if row["type"] == "Income":
            report["income"] = row["total"]
        else:
            report["expense"] = row["total"]

    report["balance"] = report["income"] - report["expense"]
    return jsonify(report)


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)                                                                                                                                        
