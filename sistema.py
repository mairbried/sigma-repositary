# =========================
# IMPORTI (bibliotēkas)
# =========================
from flask import Flask, render_template_string, request, redirect, session
# Flask = web serveris
# render_template_string = HTML ielikšana Python stringā
# request = saņem datus no formas
# redirect = pārsūta uz citu lapu
# session = lietotāja login atmiņa

import os
# os = failu sistēmas darbi (faili, pārbaude vai eksistē)


# =========================
# FLASK APP IZVEIDE
# =========================
app = Flask(__name__)
# izveido web aplikāciju

app.secret_key = "secret123"
# nepieciešams session (login sistēmai)


# =========================
# LIETOTĀJU FAILS
# =========================
USER_FILE = "users.txt"
# fails kur glabājas lietotāji (user,password)


# ja fails neeksistē → izveido tukšu
if not os.path.exists(USER_FILE):
    open(USER_FILE, "w").close()


# =========================
# PAROLES DROŠĪBA
# =========================
def parole_ok(p):
    """
    Funkcija pārbauda vai parole ir droša

    NOTEIKUMI:
    - vismaz 8 simboli
    - vismaz 1 lielais burts
    - vismaz 1 cipars
    """

    if len(p) < 8:
        return False  # par īsu

    if not any(c.isupper() for c in p):
        return False  # nav lielā burta

    if not any(c.isdigit() for c in p):
        return False  # nav cipara

    return True  # parole ir ok


# =========================
# HTML (UI)
# =========================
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

.item {
    background: rgba(255,255,255,0.1);
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 10px;
    backdrop-filter: blur(10px);
}
</style>

</head>

<body>

<div class="container py-5">

<h1 class="text-center">📦 Inventārs</h1>

{% if not session.get("user") %}

<!-- JA NAV LOGIN -->

<div class="card bg-dark p-4 mb-3">
<h3>Login</h3>
<form method="post" action="/login">

<input class="form-control my-2" name="user" placeholder="Lietotājs">
<!-- input lauks lietotājam -->

<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<!-- parole -->

<button class="btn btn-primary w-100">Login</button>
<!-- poga kas sūta datus uz /login -->
</form>
</div>

<div class="card bg-dark p-4">
<h3>Reģistrācija</h3>
<form method="post" action="/register">

<input class="form-control my-2" name="user" placeholder="Lietotājs">
<!-- lietotāja vārds -->

<input class="form-control my-2" name="pass" type="password" placeholder="Parole">
<!-- parole -->

<button class="btn btn-success w-100">Reģistrēties</button>
</form>
</div>

{% else %}

<!-- JA IR LOGIN -->

<div class="d-flex justify-content-between">
<h3>Sveiks, {{session.user}}</h3>
<!-- rāda lietotāja vārdu -->

<a href="/logout" class="btn btn-danger">Logout</a>
<!-- izlogoties -->
</div>

<br>

<!-- PIEVIENO INVENTĀRU -->
<div class="card bg-dark p-3 mb-3">
<form method="post">

<input name="nosaukums" class="form-control my-2" placeholder="Nosaukums">
<!-- preces nosaukums -->

<input name="daudzums" class="form-control my-2" type="number" placeholder="Daudzums">
<!-- preces daudzums -->

<button class="btn btn-primary w-100">Pievienot</button>
</form>
</div>

<!-- SARAKSTS -->
{% for i in inventars %}

<div class="item">

<strong>{{i.nosaukums}}</strong>
<!-- parāda nosaukumu -->

<br>

Daudzums: {{i.daudzums}}
<!-- parāda daudzumu -->

<br>

<span class="badge bg-info">{{i.statuss}}</span>
<!-- parāda statusu -->

<br><br>

<!-- STATUSA MAIŅA -->
<a href="/status/{{loop.index0}}/pieejams" class="btn btn-success btn-sm">Pieejams</a>
<a href="/status/{{loop.index0}}/aizņemts" class="btn btn-warning btn-sm">Aizņemts</a>
<a href="/status/{{loop.index0}}/bojāts" class="btn btn-danger btn-sm">Bojāts</a>

<br><br>

<!-- DAUDZUMA MAIŅA -->
<a href="/add/{{loop.index0}}" class="btn btn-success btn-sm">➕</a>
<!-- palielina daudzumu -->

<a href="/remove/{{loop.index0}}" class="btn btn-warning btn-sm">➖</a>
<!-- samazina daudzumu -->

<br><br>

<a href="/delete/{{loop.index0}}" class="btn btn-outline-light btn-sm">Dzēst</a>
<!-- izdzēš item -->

</div>

{% endfor %}

{% endif %}

</div>

</body>
</html>
"""


# =========================
# FUNKCIJA: faila nosaukums
# =========================
def get_file():
    """
    Atgriež failu konkrētam lietotājam

    piemērs:
    janis → janis_inv.txt
    """
    return f"{session['user']}_inv.txt"


# =========================
# FUNKCIJA: ielādē datus
# =========================
def load():
    inv = []  # tukšs saraksts

    # pārbauda vai fails eksistē
    if os.path.exists(get_file()):

        with open(get_file()) as f:
            for r in f:
                parts = r.strip().split(",")

                # sadala: nosaukums, daudzums, statuss
                if len(parts) == 3:
                    n, d, s = parts

                    inv.append({
                        "nosaukums": n,
                        "daudzums": int(d),
                        "statuss": s
                    })

    return inv


# =========================
# FUNKCIJA: saglabā datus
# =========================
def save(inv):
    with open(get_file(), "w") as f:
        for i in inv:
            f.write(f"{i['nosaukums']},{i['daudzums']},{i['statuss']}\n")


# =========================
# GALVENĀ LAPA
# =========================
@app.route("/", methods=["GET", "POST"])
def home():
    """
    GET → rāda lapu
    POST → pievieno jaunu item
    """

    if not session.get("user"):
        return render_template_string(HTML)

    inv = load()

    # ja pievieno jaunu item
    if request.method == "POST":
        inv.append({
            "nosaukums": request.form["nosaukums"],
            "daudzums": int(request.form["daudzums"]),
            "statuss": "pieejams"
        })
        save(inv)

    return render_template_string(HTML, inventars=inv)


# =========================
# PIEVIENOT +1
# =========================
@app.route("/add/<int:id>")
def add(id):
    inv = load()

    if 0 <= id < len(inv):
        inv[id]["daudzums"] += 1  # palielina skaitu

    save(inv)
    return redirect("/")


# =========================
# NOŅEMT -1
# =========================
@app.route("/remove/<int:id>")
def remove(id):
    inv = load()

    if 0 <= id < len(inv):
        if inv[id]["daudzums"] > 0:
            inv[id]["daudzums"] -= 1  # samazina skaitu

    save(inv)
    return redirect("/")


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["POST"])
def login():
    u = request.form["user"]
    p = request.form["pass"]

    # pārbauda visus user failā
    with open(USER_FILE) as f:
        for r in f:
            user, pw = r.strip().split(",")

            if u == user and p == pw:
                session["user"] = u  # ielogojas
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
        return "Parole nav droša!"

    with open(USER_FILE, "a") as f:
        f.write(f"{u},{p}\n")

    return redirect("/")


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.pop("user", None)  # izņem no atmiņas
    return redirect("/")


# =========================
# DZĒST
# =========================
@app.route("/delete/<int:id>")
def delete(id):
    inv = load()

    if 0 <= id < len(inv):
        inv.pop(id)

    save(inv)
    return redirect("/")


# =========================
# STATUS
# =========================
@app.route("/status/<int:id>/<status>")
def status(id, status):
    inv = load()

    if 0 <= id < len(inv):
        inv[id]["statuss"] = status

    save(inv)
    return redirect("/")


# =========================
# START SERVER
# =========================
app.run(debug=True)