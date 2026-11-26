from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('finance.db')
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return "Finance and Expense Management API is Running!"

@app.route('/add-expense', methods=['POST'])
def add_expense():
    data = request.get_json()

    title = data.get('title')
    amount = data.get('amount')
    date = data.get('date')

    if not title or amount is None or not date:
        return jsonify({"message": "All fields are required"}), 400

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO transactions (title, amount, type, date) VALUES (?, ?, ?, ?)',
        (title, amount, 'Expense', date)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Expense added successfully!"}), 201

@app.route('/expenses', methods=['GET'])
def get_expenses():
    conn = get_db_connection()
    expenses = conn.execute(
        'SELECT * FROM transactions'
    ).fetchall()
    conn.close()

    return jsonify([dict(row) for row in expenses])
@app.route('/delete-expense/<int:id>', methods=['DELETE'])
def delete_expense(id):
    conn = get_db_connection()

    expense = conn.execute(
        'SELECT * FROM transactions WHERE id = ?', (id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return jsonify({"message": "Expense not found"}), 404

    conn.execute(
        'DELETE FROM transactions WHERE id = ?', (id,)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Expense deleted successfully!"})
@app.route('/update-expense/<int:id>', methods=['PUT'])
def update_expense(id):
    data = request.get_json()

    title = data.get('title')
    amount = data.get('amount')
    date = data.get('date')

    if not title or amount is None or not date:
        return jsonify({"message": "All fields are required"}), 400

    conn = get_db_connection()

    expense = conn.execute(
        'SELECT * FROM transactions WHERE id = ?', (id,)
    ).fetchone()

    if expense is None:
        conn.close()
        return jsonify({"message": "Expense not found"}), 404

    conn.execute(
        'UPDATE transactions SET title = ?, amount = ?, date = ? WHERE id = ?',
        (title, amount, date, id)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Expense updated successfully!"})
@app.route('/add-income', methods=['POST'])
def add_income():
    data = request.get_json()

    title = data.get('title')
    amount = data.get('amount')
    date = data.get('date')

    if not title or amount is None or not date:
        return jsonify({"message": "All fields are required"}), 400

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO transactions (title, amount, type, date) VALUES (?, ?, ?, ?)',
        (title, amount, 'Income', date)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Income added successfully!"}), 201
if __name__ == '__main__':
    create_table()
    app.run(debug=True)