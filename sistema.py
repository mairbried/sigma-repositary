from flask import Flask, render_template_string, request, redirect, session
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "secret123"

DB = "inventars.db"


# =========================
# DATUBĀZE
# =========================
def db():
    return sqlite3.connect(DB)


def init_db():
    conn = db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        blocked TEXT DEFAULT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        name TEXT,
        amount INTEGER,
        statuss TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


init_db()


# =========================
# PAROLES NOTEIKUMI
# =========================
def parole_ok(p):
    if len(p) < 8:
        return False
    if not any(c.isupper() for c in p):
        return False
    if not any(c.isdigit() for c in p):
        return False
    return True


# =========================
# IELĀDĒ INVENTĀRU
# =========================
def load():
    conn = db()
    c = conn.cursor()

    c.execute("""
    SELECT id, name, amount, statuss
    FROM inventory
    WHERE user_id=?
    """, (session["user_id"],))

    rows = c.fetchall()
    conn.close()

    inv = []
    for r in rows:
        inv.append({
            "id": r[0],
            "name": r[1],
            "amount": r[2],
            "statuss": r[3]
        })

    return inv


# =========================
# HTML
# =========================
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Inventārs</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body {
    background: linear-gradient(135deg,#1e3c72,#2a5298);
    color:white;
    min-height:100vh;
}
.item{
    background:rgba(255,255,255,0.1);
    border-radius:15px;
    padding:15px;
    margin-bottom:10px;
}
</style>
</head>
<body>
<div class="container py-5">
<h1 class="text-center">📦 Inventārs</h1>

{% if not session.get("user_id") %}

<div class="card bg-dark p-4 mb-3">
<h3>Login</h3>
<form method="post" action="/login">
<input class="form-control my-2" name="user" placeholder="Lietotājs">
<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<button class="btn btn-primary w-100">Login</button>
</form>
</div>

<div class="card bg-dark p-4">
<h3>Reģistrācija</h3>
<form method="post" action="/register">
<input class="form-control my-2" name="user" placeholder="Lietotājs">
<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<button class="btn btn-success w-100">Reģistrēties</button>
</form>
</div>

{% else %}

<div class="d-flex justify-content-between">
<h3>Sveiks, {{session.username}}</h3>
<a href="/logout" class="btn btn-danger">Logout</a>
</div>

<br>

<div class="card bg-dark p-3 mb-3">
<form method="post">
<input name="name" class="form-control my-2" placeholder="Nosaukums">
<input name="amount" class="form-control my-2" type="number" placeholder="Daudzums">
<button class="btn btn-primary w-100">Pievienot</button>
</form>
</div>

{% for i in inventars %}
<div class="item">
<strong>{{i.name}}</strong><br>
Daudzums: {{i.amount}}<br>
<span class="badge bg-info">{{i.statuss}}</span>

<br><br>

<a href="/status/{{i.id}}/pieejams" class="btn btn-success btn-sm">Pieejams</a>
<a href="/status/{{i.id}}/aizņemts" class="btn btn-warning btn-sm">Aizņemts</a>
<a href="/status/{{i.id}}/bojāts" class="btn btn-danger btn-sm">Bojāts</a>

<br><br>

<a href="/add/{{i.id}}" class="btn btn-success btn-sm">➕</a>
<a href="/remove/{{i.id}}" class="btn btn-warning btn-sm">➖</a>

<br><br>

<a href="/delete/{{i.id}}" class="btn btn-outline-light btn-sm">Dzēst</a>
</div>
{% endfor %}

{% endif %}
</div>
</body>
</html>
"""


# =========================
# GALVENĀ LAPA
# =========================
@app.route("/", methods=["GET", "POST"])
def home():
    if not session.get("user_id"):
        return render_template_string(HTML)

    if request.method == "POST":
        conn = db()
        c = conn.cursor()

        c.execute("""
        INSERT INTO inventory (user_id, name, amount, statuss)
        VALUES (?, ?, ?, ?)
        """, (
            session["user_id"],
            request.form["name"],
            int(request.form["amount"]),
            "pieejams"
        ))

        conn.commit()
        conn.close()

    return render_template_string(HTML, inventars=load())


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["POST"])
def login():
    u = request.form["user"]
    p = request.form["pass"]

    conn = db()
    c = conn.cursor()

    c.execute("""
    SELECT id, username, password, blocked
    FROM users
    WHERE username=?
    """, (u,))

    user = c.fetchone()
    conn.close()

    if user:
        user_id, username, stored_hash, blocked = user

        if blocked:
            return "Lietotājs bloķēts"

        if bcrypt.checkpw(
            p.encode("utf-8"),
            stored_hash.encode("utf-8")
        ):
            session["user_id"] = user_id
            session["username"] = username
            return redirect("/")

    return "Nepareizi dati"


# =========================
# REGISTER
# =========================
@app.route("/register", methods=["POST"])
def register():
    u = request.form["user"]
    p = request.form["pass"]

    if not parole_ok(p):
        return "Parole nav droša"

    hashed = bcrypt.hashpw(
        p.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    conn = db()
    c = conn.cursor()

    try:
        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (u, hashed)
        )
        conn.commit()
    except:
        return "Lietotājs jau eksistē"

    conn.close()
    return redirect("/")


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =========================
# ADD
# =========================
@app.route("/add/<int:id>")
def add(id):
    conn = db()
    c = conn.cursor()

    c.execute("""
    UPDATE inventory
    SET amount = amount + 1
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")


# =========================
# REMOVE
# =========================
@app.route("/remove/<int:id>")
def remove(id):
    conn = db()
    c = conn.cursor()

    c.execute("""
    UPDATE inventory
    SET amount = CASE
        WHEN amount > 0 THEN amount - 1
        ELSE 0
    END
    WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")


# =========================
# DELETE
# =========================
@app.route("/delete/<int:id>")
def delete(id):
    conn = db()
    c = conn.cursor()

    c.execute("DELETE FROM inventory WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/")


# =========================
# STATUS
# =========================
@app.route("/status/<int:id>/<status>")
def status(id, status):
    conn = db()
    c = conn.cursor()

    c.execute("""
    UPDATE inventory
    SET statuss=?
    WHERE id=?
    """, (status, id))

    conn.commit()
    conn.close()

    return redirect("/")


# =========================
# START
# =========================
app.run(debug=True)