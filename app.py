from flask import Flask, render_template, request, redirect
import sqlite3
import re   # ✅ for email validation

app = Flask(__name__)

# Database connection
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# Home + Search
@app.route('/')
def index():
    search = request.args.get('search')

    conn = get_db()

    if search:
        contacts = conn.execute(
            "SELECT * FROM contacts WHERE fname LIKE ? OR lname LIKE ? OR email LIKE ?",
            ('%' + search + '%', '%' + search + '%', '%' + search + '%')
        ).fetchall()
    else:
        contacts = conn.execute("SELECT * FROM contacts").fetchall()

    conn.close()
    return render_template("index.html", contacts=contacts, search=search)

# Add contact (WITH VALIDATION)
@app.route('/add', methods=["GET", "POST"])
def add():
    if request.method == "POST":
        fname = request.form["fname"]
        lname = request.form["lname"]
        address = request.form["address"]
        email = request.form["email"]
        phone = request.form["phone"]

        conn = get_db()

        # 🔥 1. Email format validation
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        if not re.match(pattern, email):
            conn.close()
            return "❌ Invalid email format!"

        # 🔥 2. Duplicate email check
        existing = conn.execute(
            "SELECT * FROM contacts WHERE email=?", (email,)
        ).fetchone()

        if existing:
            conn.close()
            return "⚠️ Email already exists! Please use another email."

        # Insert data
        conn.execute(
            "INSERT INTO contacts (fname, lname, address, email, phone) VALUES (?, ?, ?, ?, ?)",
            (fname, lname, address, email, phone)
        )
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template("add.html")

# Edit contact
@app.route('/edit/<int:id>', methods=["GET", "POST"])
def edit(id):
    conn = get_db()

    if request.method == "POST":
        fname = request.form["fname"]
        lname = request.form["lname"]
        address = request.form["address"]
        email = request.form["email"]
        phone = request.form["phone"]

        conn.execute(
            "UPDATE contacts SET fname=?, lname=?, address=?, email=?, phone=? WHERE id=?",
            (fname, lname, address, email, phone, id)
        )
        conn.commit()
        conn.close()
        return redirect('/')

    contact = conn.execute("SELECT * FROM contacts WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("edit.html", contact=contact)

# Delete contact
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM contacts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# Run app
if __name__ == "__main__":
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fname TEXT,
            lname TEXT,
            address TEXT,
            email TEXT UNIQUE,
            phone TEXT
        )
    ''')
    conn.close()

    app.run(debug=True)