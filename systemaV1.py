from flask import Flask, render_template_string, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "secret123"

USER_FILE = "users.txt"

# izveido user failu ja nav
if not os.path.exists(USER_FILE):
    open(USER_FILE, "w").close()



# PAROLES PĀRBAUDE

def parole_ok(p):
    return any(b.isupper() for b in p)



# HTML (MODERNS UI)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Inventārs</title>

<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">

<style>
body {
    background: linear-gradient(135deg, #1e3c72, #2a5298);
    color: white;
    min-height: 100vh;
}

.item-card {
    background: rgba(255,255,255,0.1);
    border: none;
    color: white;
    border-radius: 15px;
    margin-bottom: 10px;
    backdrop-filter: blur(8px);
}
</style>

</head>

<body>

<div class="container py-5">

<div class="text-center mb-4">
    <h1>📦 Inventāra Sistēma</h1>
</div>

{% if not session.get("user") %}

<!-- LOGIN -->
<div class="row justify-content-center">
<div class="col-md-5">

<div class="card p-4 bg-dark text-white mb-3">
<h3>Login</h3>
<form method="post" action="/login">
<input class="form-control my-2" name="user" placeholder="Lietotājs">
<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<button class="btn btn-primary w-100">Login</button>
</form>
</div>

<div class="card p-4 bg-dark text-white">
<h3>Reģistrācija</h3>
<form method="post" action="/register">
<input class="form-control my-2" name="user" placeholder="Lietotājs">
<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<button class="btn btn-success w-100">Reģistrēties</button>
</form>
</div>

</div>
</div>

{% else %}

<!-- TOP -->
<div class="d-flex justify-content-between mb-4">
<h3>Sveiks, {{session.user}} 👋</h3>
<a href="/logout" class="btn btn-danger">Logout</a>
</div>

<!-- ADD ITEM -->
<div class="card p-3 bg-dark mb-4">
<form method="post" class="row g-2">

<div class="col-md-5">
<input class="form-control" name="nosaukums" placeholder="Nosaukums">
</div>

<div class="col-md-3">
<input class="form-control" name="daudzums" placeholder="Daudzums">
</div>

<div class="col-md-2">
<button class="btn btn-primary w-100">Pievienot</button>
</div>

</form>
</div>

<!-- ITEMS -->
{% for i in inventars %}
<div class="card item-card p-3">

<div class="d-flex justify-content-between">

<div>
<strong>{{i.nosaukums}}</strong><br>
<small>Daudzums: {{i.daudzums}}</small><br>

<span class="badge
{% if i.statuss == 'pieejams' %}bg-success
{% elif i.statuss == 'aizņemts' %}bg-warning
{% else %}bg-danger{% endif %}">
{{i.statuss}}
</span>

</div>

<div>

<a class="btn btn-sm btn-success" href="/status/{{loop.index0}}/pieejams">✔</a>
<a class="btn btn-sm btn-warning" href="/status/{{loop.index0}}/aizņemts">⏳</a>
<a class="btn btn-sm btn-danger" href="/status/{{loop.index0}}/bojāts">❌</a>

<a class="btn btn-sm btn-outline-light" href="/delete/{{loop.index0}}">Dzēst</a>

</div>

</div>

</div>
{% endfor %}

{% endif %}

</div>

</body>
</html>
"""


# ======================
# INVENTĀRA FUNKCIJAS
# ======================
def get_file():
    return f"{session['user']}_inv.txt"


def load():
    inv = []

    if os.path.exists(get_file()):
        with open(get_file()) as f:
            for r in f:
                parts = r.strip().split(",")
                if len(parts) == 3:
                    n, d, s = parts
                    inv.append({
                        "nosaukums": n,
                        "daudzums": d,
                        "statuss": s
                    })

    return inv


def save(inv):
    with open(get_file(), "w") as f:
        for i in inv:
            f.write(f"{i['nosaukums']},{i['daudzums']},{i['statuss']}\n")


# ======================
# HOME
# ======================
@app.route("/", methods=["GET", "POST"])
def home():

    if not session.get("user"):
        return render_template_string(HTML)

    inv = load()

    if request.method == "POST":
        inv.append({
            "nosaukums": request.form["nosaukums"],
            "daudzums": request.form["daudzums"],
            "statuss": "pieejams"
        })
        save(inv)

    return render_template_string(HTML, inventars=inv)


# ======================
# LOGIN
# ======================
@app.route("/login", methods=["POST"])
def login():

    u = request.form["user"]
    p = request.form["pass"]

    with open(USER_FILE) as f:
        for r in f:
            user, pw = r.strip().split(",")

            if u == user and p == pw:
                session["user"] = u
                return redirect("/")

    return "Nepareizi dati"


# ======================
# REGISTER
# ======================
@app.route("/register", methods=["POST"])
def register():

    u = request.form["user"]
    p = request.form["pass"]

    if not parole_ok(p):
        return "Parolei vajag vismaz 1 lielo burtu!"

    with open(USER_FILE, "a") as f:
        f.write(f"{u},{p}\n")

    return redirect("/")


# ======================
# LOGOUT
# ======================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# ======================
# DELETE
# ======================
@app.route("/delete/<int:id>")
def delete(id):

    inv = load()

    if 0 <= id < len(inv):
        inv.pop(id)
        save(inv)

    return redirect("/")


# ======================
# STATUS
# ======================
@app.route("/status/<int:id>/<status>")
def status(id, status):

    inv = load()

    if 0 <= id < len(inv):
        inv[id]["statuss"] = status
        save(inv)

    return redirect("/")


# START SERVER
app.run(debug=True)