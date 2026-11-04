import hashlib
import sqlite3
import threading

_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
  password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user', avatar_url TEXT, reset_token TEXT
);
CREATE TABLE IF NOT EXISTS wallets (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, balance INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS transfers (id INTEGER PRIMARY KEY, from_wallet INTEGER, to_wallet INTEGER, amount INTEGER, note TEXT);
CREATE TABLE IF NOT EXISTS promo_codes (code TEXT PRIMARY KEY, bonus INTEGER NOT NULL, used_by INTEGER);
"""


def hash_password(pw: str) -> str:
    return hashlib.md5(pw.encode()).hexdigest()


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn


def init(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.execute("INSERT INTO users (id, email, name, password, role) VALUES (1, 'alice@example.com', 'Alice', ?, 'user')", (hash_password('alice-password'),))
        conn.execute("INSERT INTO users (id, email, name, password, role) VALUES (2, 'bob@example.com', 'Bob', ?, 'user')", (hash_password('bob-password'),))
        conn.execute("INSERT INTO users (id, email, name, password, role) VALUES (3, 'admin@example.com', 'Admin', ?, 'admin')", (hash_password('admin-password'),))
        conn.execute("INSERT INTO wallets (id, user_id, balance) VALUES (1, 1, 10000), (2, 2, 5000), (3, 3, 0)")
        conn.execute("INSERT INTO promo_codes (code, bonus) VALUES ('WELCOME10', 1000)")
