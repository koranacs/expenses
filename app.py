import sqlite3
from flask import *
from datetime import date

app = Flask(__name__)

conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(20),
    password VARCHAR(20)
    )
""")

cursor.execute("""
    CREATE TABLE IF NOT EXISTS Expenses(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INT REFERENCES Users(id),
    title VARCHAR(70),
    amount INT,
    expense_date DATE
    )
""")

conn.commit()
conn.close()


def show_main_page(user_id):
    conn = sqlite3.connect("expenses.db")
    user = conn.execute("SELECT * FROM Users WHERE id = ?", (user_id,)).fetchone()

    expenses = conn.execute("SELECT title, amount, expense_date FROM Expenses WHERE user_id = ?", (user_id,)).fetchall()

    def get_stats(days):
        row = conn.execute('''
            SELECT SUM(amount), AVG(amount)
            FROM Expenses
            WHERE user_id = ? AND expense_date >= date('now', ?)
        ''', (user_id, f'-{days} days')).fetchone()

        total = round(row[0], 2) if row[0] else 0
        avg = round(row[1], 2) if row[1] else 0
        return {'total': total, 'avg': avg}

    analytics = {
        'week': get_stats(7),
        'month': get_stats(30),
        'year': get_stats(365)
    }

    conn.close()
    today = str(date.today())

    return render_template(
        'index.html',
        user_id=user[0],
        username=user[1],
        expenses=expenses,
        analytics=analytics,
        today=today
    )


@app.route('/', methods=['GET', 'POST'])
def home():
    error = None

    if request.method == 'POST':
        action = request.form.get('action')

        
        if action == 'register':
            username = request.form.get('username')
            password = request.form.get('password')
            conn = sqlite3.connect('expenses.db')
            existing_user = conn.execute('SELECT * FROM Users WHERE username = ?', (username,)).fetchone()

            if existing_user:
                error = 'Пользователь с таким именем уже существует!'
                conn.close()
            else:
                cursor = conn.execute('INSERT INTO Users (username, password) VALUES (?, ?)', (username, password))
                conn.commit()
                new_user_id = cursor.lastrowid
                conn.close()
                return show_main_page(new_user_id)

        
        elif action == 'login':
            username = request.form.get('username')
            password = request.form.get('password')
            conn = sqlite3.connect('expenses.db')
            user = conn.execute('SELECT * FROM Users WHERE username = ? AND password = ?', (username, password)).fetchone()
            conn.close()

            if user:
                return show_main_page(user[0])
            else:
                error = 'Неверный логин или пароль!'

        
        elif action == 'add_expense':
            user_id = request.form.get('user_id')
            title = request.form.get('title')
            amount = request.form.get('amount')
            expense_date = request.form.get('expense_date')

            if title and amount and expense_date:
                amount_val = float(amount)

                if amount_val > 0:
                    conn = sqlite3.connect('expenses.db')
                    conn.execute(
                        'INSERT INTO Expenses (user_id, title, amount, expense_date) VALUES (?, ?, ?, ?)',
                        (user_id, title, amount_val, expense_date)
                    )
                    conn.commit()
                    conn.close()
                    return show_main_page(user_id)

    return render_template('index.html', error=error)
app.run()