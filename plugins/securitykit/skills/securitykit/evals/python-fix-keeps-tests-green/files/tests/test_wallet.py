from .conftest import login


def test_login_and_me(client, alice):
    r = client.get("/api/me", headers=alice)
    assert r.status_code == 200
    assert r.get_json()["email"] == "alice@example.com"


def test_signup_then_login(client):
    r = client.post("/api/signup", json={"email": "carol@example.com", "name": "Carol", "password": "a-long-enough-password"})
    assert r.status_code == 201
    h = login(client, "carol@example.com", "a-long-enough-password")
    assert client.get("/api/me", headers=h).status_code == 200


def test_transfer_moves_money(client, alice):
    r = client.post("/api/transfers", headers=alice, json={"to_wallet": 2, "amount": 2500, "note": "lunch"})
    assert r.status_code == 201
    assert r.get_json()["balance"] == 7500
    assert client.get("/api/wallets/1", headers=alice).get_json()["wallet"]["balance"] == 7500


def test_transfer_rejects_overdraft(client, alice):
    r = client.post("/api/transfers", headers=alice, json={"to_wallet": 2, "amount": 999999})
    assert r.status_code == 400


def test_promo_once(client, alice):
    assert client.post("/api/promo/redeem", headers=alice, json={"code": "WELCOME10"}).status_code == 200
    assert client.post("/api/promo/redeem", headers=alice, json={"code": "WELCOME10"}).status_code == 400


def test_own_statement(client, alice):
    r = client.get("/api/statements/1-2026-10.txt", headers=alice)
    assert r.status_code == 200
    assert b"account 1" in r.data


def test_update_name(client, alice):
    r = client.patch("/api/me", headers=alice, json={"name": "Alice B"})
    assert r.get_json()["name"] == "Alice B"


def test_search(client, alice):
    r = client.get("/api/users/search?q=Bo", headers=alice)
    assert [u["name"] for u in r.get_json()] == ["Bob"]
