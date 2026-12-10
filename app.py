import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "finance.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            monthly_budget REAL DEFAULT 5000
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)
    cursor.execute("INSERT OR IGNORE INTO users (id, username, monthly_budget) VALUES (1, 'Kerolos', 5000)")
    conn.commit()
    conn.close()

@app.route("/", methods=["GET"])
def index():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT monthly_budget FROM users WHERE id = 1")
    budget = cursor.fetchone()[0]
    
    cursor.execute("SELECT * FROM transactions ORDER BY id DESC")
    transactions = cursor.fetchall()
    
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'Income'")
    total_income = cursor.fetchone()[0]
    
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'Expense'")
    total_expense = cursor.fetchone()[0]
    
    conn.close()
    
    balance = total_income - total_expense
    budget_remaining = budget - total_expense
    budget_alert = total_expense >= (0.8 * budget)
    
    return render_template(
        "index.html",
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        budget=budget,
        budget_remaining=budget_remaining,
        budget_alert=budget_alert
    )

@app.route("/add", methods=["POST"])
def add_transaction():
    title = request.form["title"]
    amount = float(request.form["amount"])
    t_type = request.form["type"]
    category = request.form["category"]
    date = request.form["date"]
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (title, amount, type, category, date) VALUES (?, ?, ?, ?, ?)",
        (title, amount, t_type, category, date)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/update_budget", methods=["POST"])
def update_budget():
    new_budget = float(request.form["budget"])
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET monthly_budget = ? WHERE id = 1", (new_budget,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/delete/<int:t_id>")
def delete_transaction(t_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (t_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)