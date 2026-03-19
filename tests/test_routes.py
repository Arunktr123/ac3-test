"""Basic tests — intentionally incomplete, no auth testing."""
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index(client):
    r = client.get("/")
    assert r.status_code == 200


def test_admin_users_no_auth(client):
    """This SHOULD fail with 401 but currently returns 200 — AC-3 violation."""
    r = client.get("/api/admin/users")
    # BUG: should be 401, is 200
    assert r.status_code == 200


def test_delete_user_no_auth(client):
    """DELETE without auth should return 401 — currently returns 200."""
    r = client.delete("/api/admin/users/1")
    # BUG: should be 401, is 200
    assert r.status_code == 200


def test_financial_report_no_auth(client):
    """Financial data should require auth — currently open."""
    r = client.get("/api/reports/financial")
    # BUG: should be 401, is 200
    assert r.status_code == 200
