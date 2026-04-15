from flask import Flask, render_template_string, request, redirect, session
import os

app = Flask(__name__)
app.secret_key = "secret123"  # nepieciešams login sistēmai

USER_FILE = "users.txt"

# izveido failu ja nav
if not os.path.exists(USER_FILE):
    open(USER_FILE, "w").close()


# ==============================
# PAROLES PĀRBAUDE
# ==============================
def parole_ok(p):
    return any(b.isupper() for b in p)


# ==============================
# HTML
# ==============================
HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Inventārs</title>
<style>
body {
    font-family: Arial;
    background: #2c3e50;
    color: white;
    text-align: center;
}

.box {
    width: 50%;
    margin: auto;
    background: #34495e;
    padding: 20px;
    border-radius: 20px;
}

input, button {
    padding: 10px;
    margin: 5px;
    border-radius: 10px;
    border: none;
}

button {
    background: #3498db;
    color: white;
}

.item {
    background: #1abc9c;
    margin: 10px;
    padding: 10px;
    border-radius: 15px;
}
</style>
</head>

<body>

<div class="box">

{% if not session.get("user") %}

<h2>Login</h2>
<form method="post" action="/login">
<input name="user" placeholder="Lietotājs">
<input name="pass" placeholder="Parole" type="password">
<button>Login</button>
</form>

<h2>Reģistrācija</h2>
<form method="post" action="/register">
<input name="user" placeholder="Lietotājs">
<input name="pass" placeholder="Parole" type="password">
<button>Reģistrēties</button>
</form>

{% else %}

<h2>Sveiks, {{session.user}}</h2>

<form method="post">
<input name="nosaukums" placeholder="Nosaukums">
<input name="daudzums" placeholder="Daudzums">
<button>Pievienot</button>
</form>

<a href="/logout"><button>Logout</button></a>

{% for i in inventars %}
<div class="item">
{{i.nosaukums}} | {{i.daudzums}} | {{i.statuss}}

<br><br>

<a href="/status/{{loop.index0}}/pieejams">Pieejams</a>
<a href="/status/{{loop.index0}}/aizņemts">Aizņemts</a>
<a href="/status/{{loop.index0}}/bojāts">Bojāts</a>

<br>

<a href="/delete/{{loop.index0}}">Dzēst</a>
</div>
{% endfor %}

{% endif %}

</div>

</body>
</html>
"""


# ==============================
# INVENTĀRA FAILS (katram savs)
# ==============================
def get_file():
    return f"{session['user']}_inv.txt"


def load():
    inv = []
    if os.path.exists(get_file()):
        with open(get_file()) as f:
            for r in f:
                n, d, s = r.strip().split(",")
                inv.append({"nosaukums": n, "daudzums": d, "statuss": s})
    return inv


def save(inv):
    with open(get_file(), "w") as f:
        for i in inv:
            f.write(f"{i['nosaukums']},{i['daudzums']},{i['statuss']}\n")


# ==============================
# HOME
# ==============================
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


# ==============================
# LOGIN
# ==============================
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


# ==============================
# REGISTER
# ==============================
@app.route("/register", methods=["POST"])
def register():
    u = request.form["user"]
    p = request.form["pass"]

    if not parole_ok(p):
        return "Parolei jābūt lielam burtam!"

    with open(USER_FILE, "a") as f:
        f.write(f"{u},{p}\n")

    return redirect("/")


# ==============================
# LOGOUT
# ==============================
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# ==============================
# DZĒST
# ==============================
@app.route("/delete/<int:id>")
def delete(id):
    inv = load()
    inv.pop(id)
    save(inv)
    return redirect("/")


# ==============================
# STATUSS
# ==============================
@app.route("/status/<int:id>/<status>")
def status(id, status):
    inv = load()
    inv[id]["statuss"] = status
    save(inv)
    return redirect("/")


# ==============================
# START
# ==============================
app.run(debug=True)