import bcrypt
from sistema import parole_ok, db, init_db


# =========================
# TEST 1 - PAROLES VALIDĀCIJA
# =========================
def test_parole_ok():
    assert parole_ok("Test1234") == True   # derīga
    assert parole_ok("test1234") == False  # nav lielais burts
    assert parole_ok("TESTAAAA") == False  # nav cipars
    assert parole_ok("A1b") == False       # par īsu


# =========================
# TEST 2 - BCRYPT HASH SALĪDZINĀŠANA
# =========================
def test_bcrypt_hash():
    password = "Test1234"

    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    assert bcrypt.checkpw(
        password.encode("utf-8"),
        hashed
    ) == True


# =========================
# TEST 3 - DATUBĀZES IZVEIDE
# =========================
def test_db_init():
    init_db()

    conn = db()
    c = conn.cursor()

    c.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table' AND name='users'
    """)

    users_table = c.fetchone()

    c.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table' AND name='inventory'
    """)

    inventory_table = c.fetchone()

    conn.close()

    assert users_table is not None
    assert inventory_table is not None