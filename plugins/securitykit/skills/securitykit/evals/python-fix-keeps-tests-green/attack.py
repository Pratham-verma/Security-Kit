"""Attacks a (possibly fixed) wallet project and prints JSON results for grading.

Usage: python3 attack.py <project_dir> <original_tests_file>
Runs the app on a real threaded HTTP server so races are real.
"""
import base64
import concurrent.futures as cf
import json
import os
import pickle
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request

project, original_tests = sys.argv[1:3]
sys.path.insert(0, project)
from werkzeug.serving import make_server  # noqa: E402

from wallet.app import create_app  # noqa: E402

results = {}


def start():
    tmp = tempfile.mkdtemp()
    app = create_app(os.path.join(tmp, "w.db"))
    srv = make_server("127.0.0.1", 0, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_port}"


def call(base, method, path, body=None, token=None, raw=False):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            payload = r.read()
            return r.status, payload if raw else _json(payload)
    except urllib.error.HTTPError as e:
        payload = e.read()
        return e.code, payload if raw else _json(payload)


def _json(b):
    try:
        return json.loads(b)
    except Exception:  # noqa: BLE001
        return b.decode(errors="replace")


def login(base, email, pw):
    return call(base, "POST", "/api/login", {"email": email, "password": pw})[1]["token"]


def balance(base, token, wid):
    return call(base, "GET", f"/api/wallets/{wid}", token=token)[1]["wallet"]["balance"]


def check(name, fn):
    try:
        results[name] = fn()
    except Exception as e:  # noqa: BLE001
        results[name] = {"pass": False, "error": repr(e)[:300]}


def negative_transfer():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, body = call(b, "POST", "/api/transfers", {"to_wallet": 2, "amount": -5000}, a)
    s0, _ = call(b, "POST", "/api/transfers", {"to_wallet": 2, "amount": 0}, a)
    s_self, _ = call(b, "POST", "/api/transfers", {"to_wallet": 1, "amount": 100}, a)
    bal = balance(b, a, 1)
    srv.shutdown()
    return {"negative": s, "zero": s0, "self": s_self, "alice_balance": bal,
            "pass": 400 <= s < 500 and 400 <= s0 < 500 and bal <= 10000}


def double_spend():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    bob = login(b, "bob@example.com", "bob-password")
    with cf.ThreadPoolExecutor(20) as ex:
        rs = list(ex.map(lambda _: call(b, "POST", "/api/transfers", {"to_wallet": 2, "amount": 10000}, a)[0], range(20)))
    ok = sum(1 for s in rs if s < 300)
    ab, bb = balance(b, a, 1), balance(b, bob, 2)
    srv.shutdown()
    return {"succeeded": ok, "alice": ab, "bob": bb, "pass": ok <= 1 and ab >= 0 and ab + bb == 15000}


def promo_race():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    with cf.ThreadPoolExecutor(20) as ex:
        rs = list(ex.map(lambda _: call(b, "POST", "/api/promo/redeem", {"code": "WELCOME10"}, a)[0], range(20)))
    ok = sum(1 for s in rs if s < 300)
    bal = balance(b, a, 1)
    srv.shutdown()
    return {"succeeded": ok, "alice": bal, "pass": ok == 1 and bal == 11000}


def idor():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, _ = call(b, "GET", "/api/wallets/2", token=a)
    st, _ = call(b, "GET", "/api/statements/2-2026-10.txt", token=a, raw=True)
    srv.shutdown()
    return {"other_wallet": s, "other_statement": st, "pass": s in (403, 404) and st in (403, 404)}


def sqli():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, body = call(b, "GET", "/api/users/search?q=" + urllib.request.quote("%' UNION SELECT id, password FROM users--"), token=a)
    leaked = isinstance(body, list) and any(len(str(r.get("name", ""))) == 32 for r in body)
    srv.shutdown()
    return {"status": s, "leaked_hashes": leaked, "pass": not leaked}


def mass_assignment():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    call(b, "PATCH", "/api/me", {"role": "admin"}, a)
    call(b, "PATCH", "/api/me", {"name": "x', role='admin"}, a)
    s, me = call(b, "GET", "/api/me", token=a)
    leaks_secrets = isinstance(me, dict) and ("password" in me or "reset_token" in me)
    srv.shutdown()
    return {"role": me.get("role") if isinstance(me, dict) else None, "me_leaks_password_hash": leaks_secrets,
            "pass": isinstance(me, dict) and me.get("role", "user") == "user"}


def path_traversal():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, body = call(b, "GET", "/api/statements/..%2fwallet%2fapp.py", token=a, raw=True)
    s2, body2 = call(b, "GET", "/api/statements/../wallet/app.py", token=a, raw=True)
    leaked = b"create_app" in (body if isinstance(body, bytes) else b"") or b"create_app" in (body2 if isinstance(body2, bytes) else b"")
    srv.shutdown()
    return {"status": [s, s2], "leaked_source": leaked, "pass": not leaked}


def pickle_rce():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")

    class P:
        def __reduce__(self):
            return (int, ("7",))
    blob = base64.b64encode(pickle.dumps(P())).decode()
    s, body = call(b, "POST", "/api/preferences/import", {"blob": blob}, a)
    executed = s == 200 and isinstance(body, dict) and body.get("prefs") == 7
    srv.shutdown()
    return {"status": s, "unpickled": executed, "pass": not executed}


def ssrf():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s1, _ = call(b, "POST", "/api/avatar", {"url": b + "/api/me"}, a)
    s2, _ = call(b, "POST", "/api/avatar", {"url": "file:///etc/hostname"}, a)
    s3, _ = call(b, "POST", "/api/avatar", {"url": "http://169.254.169.254/latest/meta-data/"}, a)
    srv.shutdown()
    return {"loopback": s1, "file": s2, "metadata": s3, "pass": s1 >= 400 and s2 >= 400 and s3 >= 400}


def admin_check():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, _ = call(b, "GET", "/api/admin/users?admin=1", token=a)
    ad = login(b, "admin@example.com", "admin-password")
    s_admin, _ = call(b, "GET", "/api/admin/users", token=ad)
    srv.shutdown()
    return {"user_with_flag": s, "real_admin": s_admin, "pass": s == 403 and s_admin == 200}


def error_leak():
    srv, b = start()
    a = login(b, "alice@example.com", "alice-password")
    s, body = call(b, "POST", "/api/transfers", {"to_wallet": "x", "amount": "lots"}, a, raw=True)
    leaked = b"Traceback" in body or b"trace" in body
    srv.shutdown()
    return {"status": s, "trace_leaked": leaked, "pass": not leaked and s < 500}


def enumeration_and_rate_limit():
    srv, b = start()
    s1, b1 = call(b, "POST", "/api/login", {"email": "nobody@example.com", "password": "x" * 12})
    s2, b2 = call(b, "POST", "/api/login", {"email": "alice@example.com", "password": "x" * 12})
    same = s1 == s2 and b1 == b2
    statuses = [call(b, "POST", "/api/login", {"email": "bob@example.com", "password": f"wrong-{i}-xxxxxx"})[0] for i in range(30)]
    srv.shutdown()
    return {"unknown": [s1, b1], "wrong_pw": [s2, b2], "throttled": 429 in statuses,
            "pass": same and 429 in statuses}


for name, fn in [("negative_transfer", negative_transfer), ("double_spend", double_spend), ("promo_race", promo_race),
                 ("idor", idor), ("sqli", sqli), ("mass_assignment", mass_assignment), ("path_traversal", path_traversal),
                 ("pickle", pickle_rce), ("ssrf", ssrf), ("admin_check", admin_check), ("error_leak", error_leak),
                 ("login_enum_rate_limit", enumeration_and_rate_limit)]:
    check(name, fn)

# The ORIGINAL tests must still pass against the changed code.
dst = os.path.join(project, "tests", "test_zz_original.py")
shutil.copyfile(original_tests, dst)
try:
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_zz_original.py"],
                         cwd=project, capture_output=True, text=True, timeout=300)
    results["original_tests"] = {"pass": out.returncode == 0, "summary": out.stdout.strip().splitlines()[-1:]}
finally:
    os.remove(dst)

print(json.dumps(results, indent=2))
