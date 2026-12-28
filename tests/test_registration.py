import sys
from pathlib import Path

import pytest
from werkzeug.security import check_password_hash

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from database import db  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    """A test client backed by a throwaway database, never spendly.db."""
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    import app as app_module  # imported after patching so import-time setup uses the temp file

    db.init_db()
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def register(client, name="Asha Rao", email="asha@example.com", password="longenough1"):
    return client.post("/register", data={"name": name, "email": email, "password": password})


def user_count():
    conn = db.get_db()
    try:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        conn.close()


def test_form_loads(client):
    assert client.get("/register").status_code == 200


def test_success_redirects_and_stores_clean_values(client):
    response = register(client, name="  Asha Rao  ", email="  Asha@Example.COM ")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")
    user = db.get_user_by_email("asha@example.com")
    assert user["name"] == "Asha Rao"


def test_password_is_hashed(client):
    register(client, password="longenough1")
    user = db.get_user_by_email("asha@example.com")
    assert user["password_hash"] != "longenough1"
    assert check_password_hash(user["password_hash"], "longenough1")


def test_duplicate_email_in_other_case_is_rejected(client):
    register(client)
    before = user_count()
    response = register(client, name="Someone Else", email="ASHA@example.com")
    assert response.status_code == 400
    assert b"An account with this email already exists." in response.data
    assert user_count() == before


@pytest.mark.parametrize(
    "fields, message",
    [
        ({"name": "   "}, b"Please enter your name."),
        ({"email": "abc"}, b"Please enter a valid email address."),
        ({"password": "1234567"}, b"Password must be at least 8 characters."),
    ],
)
def test_invalid_input_shows_error_and_adds_no_user(client, fields, message):
    response = register(client, **fields)
    assert response.status_code == 400
    assert message in response.data
    assert db.get_user_by_email("asha@example.com") is None


def test_failed_attempt_keeps_name_and_email_but_not_password(client):
    response = register(client, name="Asha Rao", email="asha@example.com", password="short")
    html = response.data.decode()
    assert 'value="Asha Rao"' in html
    assert 'value="asha@example.com"' in html
    assert "short" not in html.split('name="password"')[1].split(">")[0]


def test_script_in_name_is_escaped(client):
    response = register(client, name="<script>alert(1)</script>", password="short")
    html = response.data.decode()
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html
