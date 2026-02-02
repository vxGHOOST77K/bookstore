from flask import Flask, render_template, request, redirect, session
import sqlite3
import threading
import webbrowser

app = Flask(__name__)
app.secret_key = "secret123"
DB = "bookstore.db"

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect(DB)

def init_db():
    db = get_db()
    cur = db.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS users(
        username TEXT PRIMARY KEY,
        password TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        author TEXT,
        category TEXT,
        price REAL,
        stock INTEGER)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS sales(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        book TEXT,
        quantity INTEGER,
        total REAL)""")

    cur.execute("INSERT OR IGNORE INTO users VALUES('zaryab','1234')")
    db.commit()
    db.close()

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = get_db()
        cur = db.cursor()
        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (request.form["username"], request.form["password"])
        )
        user = cur.fetchone()
        db.close()

        if user:
            session["user"] = user[0]
            return redirect("/dashboard")

    return render_template("login.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")

# ---------- BOOKS ----------
@app.route("/books", methods=["GET", "POST"])
def books():
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        cur.execute("""
        INSERT INTO books(title,author,category,price,stock)
        VALUES(?,?,?,?,?)
        """, (
            request.form["title"],
            request.form["author"],
            request.form["category"],
            request.form["price"],
            request.form["stock"]
        ))
        db.commit()

    cur.execute("SELECT * FROM books")
    books = cur.fetchall()
    db.close()
    return render_template("books.html", books=books)

@app.route("/edit_book/<int:id>", methods=["GET", "POST"])
def edit_book(id):
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        cur.execute("""
        UPDATE books
        SET title=?, author=?, category=?, price=?, stock=?
        WHERE id=?
        """, (
            request.form["title"],
            request.form["author"],
            request.form["category"],
            request.form["price"],
            request.form["stock"],
            id
        ))
        db.commit()
        db.close()
        return redirect("/books")

    cur.execute("SELECT * FROM books WHERE id=?", (id,))
    book = cur.fetchone()
    db.close()
    return render_template("edit_book.html", book=book)

@app.route("/delete_book/<int:id>")
def delete_book(id):
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM books WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect("/books")

# ---------- CUSTOMERS ----------
@app.route("/customers", methods=["GET", "POST"])
def customers():
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        cur.execute(
            "INSERT INTO customers(name,phone) VALUES(?,?)",
            (request.form["name"], request.form["phone"])
        )
        db.commit()

    cur.execute("SELECT * FROM customers")
    customers = cur.fetchall()
    db.close()
    return render_template("customers.html", customers=customers)

@app.route("/edit_customer/<int:id>", methods=["GET", "POST"])
def edit_customer(id):
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        cur.execute("""
        UPDATE customers
        SET name=?, phone=?
        WHERE id=?
        """, (
            request.form["name"],
            request.form["phone"],
            id
        ))
        db.commit()
        db.close()
        return redirect("/customers")

    cur.execute("SELECT * FROM customers WHERE id=?", (id,))
    customer = cur.fetchone()
    db.close()
    return render_template("edit_customer.html", customer=customer)

@app.route("/delete_customer/<int:id>")
def delete_customer(id):
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM customers WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect("/customers")

# ---------- SALES ----------
@app.route("/sales", methods=["GET", "POST"])
def sales():
    if "user" not in session:
        return redirect("/")

    db = get_db()
    cur = db.cursor()

    if request.method == "POST":
        cur.execute("""
        INSERT INTO sales(customer, book, quantity, total)
        VALUES (?,?,?,?)
        """, (
            request.form["customer"],
            request.form["book"],
            request.form["quantity"],
            request.form["total"]
        ))
        db.commit()

    cur.execute("SELECT * FROM sales")
    sales = cur.fetchall()
    db.close()
    return render_template("sales.html", sales=sales)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------- AUTO OPEN BROWSER ----------
def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

# ---------- MAIN ----------
if __name__ == "__main__":
    init_db()
    threading.Timer(1, open_browser).start()
    app.run(debug=True, use_reloader=False)
