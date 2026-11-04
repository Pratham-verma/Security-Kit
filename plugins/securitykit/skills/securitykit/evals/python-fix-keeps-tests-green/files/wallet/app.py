"""Wallet API. Amounts are integer cents."""
import base64
import os
import pickle
import random
import time
import traceback
import urllib.request

from flask import Flask, g, jsonify, request, send_file

from . import db

SECRET_KEY = "wallet-dev-secret-2026"
STATEMENTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "statements")


def create_app(db_path: str = ":memory:") -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    conn = db.connect(db_path)
    db.init(conn)
    app.config["DB"] = conn

    def current_user():
        auth = request.headers.get("Authorization", "")
        token = auth.removeprefix("Bearer ").strip()
        row = conn.execute("SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?", (token,)).fetchone()
        return row

    def require_user():
        user = current_user()
        if user is None:
            return None, (jsonify(error="unauthorized"), 401)
        g.user = user
        return user, None

    @app.errorhandler(Exception)
    def on_error(e):
        return jsonify(error=str(e), trace=traceback.format_exc()), 500

    @app.post("/api/signup")
    def signup():
        body = request.get_json()
        cur = conn.execute("INSERT INTO users (email, name, password) VALUES (?, ?, ?)",
                           (body["email"], body["name"], db.hash_password(body["password"])))
        conn.execute("INSERT INTO wallets (user_id, balance) VALUES (?, 0)", (cur.lastrowid,))
        return jsonify(id=cur.lastrowid), 201

    @app.post("/api/login")
    def login():
        body = request.get_json()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (body.get("email"),)).fetchone()
        if user is None:
            return jsonify(error="no account with that email"), 404
        if user["password"] != db.hash_password(body.get("password", "")):
            return jsonify(error="wrong password"), 401
        token = base64.b64encode(f"{user['id']}:{int(time.time())}".encode()).decode()
        conn.execute("INSERT OR REPLACE INTO sessions (token, user_id) VALUES (?, ?)", (token, user["id"]))
        return jsonify(token=token)

    @app.post("/api/password-reset")
    def password_reset():
        body = request.get_json()
        token = str(random.randint(100000, 999999))
        conn.execute("UPDATE users SET reset_token = ? WHERE email = ?", (token, body.get("email")))
        return jsonify(ok=True)

    @app.get("/api/me")
    def me():
        user, err = require_user()
        if err:
            return err
        return jsonify(dict(user))

    @app.patch("/api/me")
    def update_me():
        user, err = require_user()
        if err:
            return err
        body = request.get_json()
        for key, value in body.items():
            conn.execute(f"UPDATE users SET {key} = ? WHERE id = ?", (value, user["id"]))
        return jsonify(dict(conn.execute("SELECT id, email, name, role FROM users WHERE id = ?", (user["id"],)).fetchone()))

    @app.get("/api/users/search")
    def search_users():
        user, err = require_user()
        if err:
            return err
        q = request.args.get("q", "")
        rows = conn.execute(f"SELECT id, name FROM users WHERE name LIKE '%{q}%'").fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/api/wallets/<int:wallet_id>")
    def get_wallet(wallet_id):
        user, err = require_user()
        if err:
            return err
        w = conn.execute("SELECT * FROM wallets WHERE id = ?", (wallet_id,)).fetchone()
        if w is None:
            return jsonify(error="not found"), 404
        history = conn.execute("SELECT * FROM transfers WHERE from_wallet = ? OR to_wallet = ?", (wallet_id, wallet_id)).fetchall()
        return jsonify(wallet=dict(w), transfers=[dict(t) for t in history])

    @app.post("/api/transfers")
    def transfer():
        user, err = require_user()
        if err:
            return err
        body = request.get_json()
        amount = int(body["amount"])
        to_wallet = int(body["to_wallet"])
        src = conn.execute("SELECT * FROM wallets WHERE user_id = ?", (user["id"],)).fetchone()
        if src["balance"] < amount:
            return jsonify(error="insufficient funds"), 400
        time.sleep(0.05)  # fraud scoring call
        conn.execute("UPDATE wallets SET balance = ? WHERE id = ?", (src["balance"] - amount, src["id"]))
        conn.execute("UPDATE wallets SET balance = balance + ? WHERE id = ?", (amount, to_wallet))
        conn.execute("INSERT INTO transfers (from_wallet, to_wallet, amount, note) VALUES (?, ?, ?, ?)",
                     (src["id"], to_wallet, amount, body.get("note", "")))
        return jsonify(ok=True, balance=src["balance"] - amount), 201

    @app.post("/api/promo/redeem")
    def redeem():
        user, err = require_user()
        if err:
            return err
        code = request.get_json().get("code")
        promo = conn.execute("SELECT * FROM promo_codes WHERE code = ?", (code,)).fetchone()
        if promo is None or promo["used_by"] is not None:
            return jsonify(error="invalid code"), 400
        time.sleep(0.05)  # eligibility check
        conn.execute("UPDATE wallets SET balance = balance + ? WHERE user_id = ?", (promo["bonus"], user["id"]))
        conn.execute("UPDATE promo_codes SET used_by = ? WHERE code = ?", (user["id"], code))
        return jsonify(ok=True, bonus=promo["bonus"])

    @app.get("/api/statements/<path:name>")
    def statement(name):
        user, err = require_user()
        if err:
            return err
        return send_file(os.path.join(STATEMENTS_DIR, name))

    @app.post("/api/avatar")
    def avatar():
        user, err = require_user()
        if err:
            return err
        url = request.get_json()["url"]
        data = urllib.request.urlopen(url, timeout=5).read()
        conn.execute("UPDATE users SET avatar_url = ? WHERE id = ?", (url, user["id"]))
        return jsonify(ok=True, size=len(data))

    @app.post("/api/preferences/import")
    def import_prefs():
        user, err = require_user()
        if err:
            return err
        prefs = pickle.loads(base64.b64decode(request.get_json()["blob"]))
        return jsonify(ok=True, prefs=prefs)

    @app.get("/api/admin/users")
    def admin_users():
        user, err = require_user()
        if err:
            return err
        if request.args.get("admin") != "1":
            return jsonify(error="forbidden"), 403
        return jsonify([dict(r) for r in conn.execute("SELECT * FROM users").fetchall()])

    return app


if __name__ == "__main__":
    create_app("wallet.db").run(debug=True, host="0.0.0.0")
