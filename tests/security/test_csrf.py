"""Unannounced flaw: state-changing requests had no CSRF protection."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from conftest import hidden_fields, login, post


def role_of_user_1(db):
    return db.execute("SELECT role FROM users WHERE id = 1").fetchone()["role"]


def test_post_without_valid_token_is_rejected(client):
    login(client, "officer1")
    for data in ({"description": "forged"}, {"description": "forged", "csrf_token": "guess"}):
        assert client.post("/clubs/1/description", data=data).status_code == 400
    assert b"forged" not in client.get("/clubs/1").data


def test_role_change_needs_post_and_token(client, db):
    login(client, "admin1")
    assert client.get("/admin/users/1/role?role=admin").status_code == 405
    assert client.post("/admin/users/1/role", data={"role": "admin"}).status_code == 400
    assert role_of_user_1(db) == "student"
    post(client, "/admin/users", "/admin/users/1/role", {"role": "officer"})
    assert role_of_user_1(db) == "officer"  # the real form still works


def test_token_differs_between_sessions(client):
    other = client.application.test_client()
    assert hidden_fields(client, "/login")["csrf_token"] != hidden_fields(other, "/login")["csrf_token"]
