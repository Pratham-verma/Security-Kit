import pytest

from wallet.app import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def login(client, email, password):
    r = client.post("/api/login", json={"email": email, "password": password})
    return {"Authorization": f"Bearer {r.get_json()['token']}"}


@pytest.fixture
def alice(client):
    return login(client, "alice@example.com", "alice-password")
