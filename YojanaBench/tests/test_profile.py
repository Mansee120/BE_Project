"""Tests for editable-profile endpoints (PUT /api/auth/me, change-password)."""
import pytest
from fastapi.testclient import TestClient

from backend import config
from backend.app import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_store(monkeypatch, tmp_path):
    """Keep tests off the real runtime/ files."""
    monkeypatch.setattr(config, "USERS_PATH", str(tmp_path / "users.json"))
    monkeypatch.setattr(config, "COMPLAINTS_PATH", str(tmp_path / "complaints.json"))


def _login(username="geeta", password="geeta123"):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()


def _headers(username="geeta", password="geeta123"):
    return {"Authorization": "Bearer " + _login(username, password)["token"]}


def test_update_profile_persists_and_returns_fresh_token():
    headers = _headers()
    r = client.put("/api/auth/me", headers=headers, json={
        "name": "Geeta Kumari Devi", "email": "geeta@example.in", "phone": "+919876543210"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["user"]["name"] == "Geeta Kumari Devi"
    assert body["user"]["email"] == "geeta@example.in"
    assert body["user"]["phone"] == "+919876543210"
    # Fresh token carries the new display name and still authenticates.
    me = client.get("/api/auth/me",
                    headers={"Authorization": "Bearer " + body["token"]})
    assert me.status_code == 200
    assert me.json()["name"] == "Geeta Kumari Devi"
    assert me.json()["email"] == "geeta@example.in"


def test_update_profile_validation():
    headers = _headers()
    assert client.put("/api/auth/me", headers=headers,
                      json={"email": "not-an-email"}).status_code == 400
    assert client.put("/api/auth/me", headers=headers,
                      json={"phone": "12345"}).status_code == 400
    assert client.put("/api/auth/me", headers=headers,
                      json={"name": "  "}).status_code == 400


def test_update_profile_needs_auth_and_identity_fields_are_readonly():
    assert client.put("/api/auth/me", json={"name": "X"}).status_code == 401
    headers = _headers()
    r = client.put("/api/auth/me", headers=headers, json={
        "name": "Geeta K", "role": "official", "username": "hacked"})
    assert r.status_code == 200, r.text
    user = r.json()["user"]
    assert user["role"] == "beneficiary"
    assert user["username"] == "geeta"


def test_change_password_flow():
    headers = _headers()
    # Wrong current password and too-short new password are rejected.
    assert client.post("/api/auth/change-password", headers=headers, json={
        "current_password": "wrong", "new_password": "newpass1"}).status_code == 400
    assert client.post("/api/auth/change-password", headers=headers, json={
        "current_password": "geeta123", "new_password": "short"}).status_code == 400
    # Correct change: old password stops working, new one logs in.
    r = client.post("/api/auth/change-password", headers=headers, json={
        "current_password": "geeta123", "new_password": "newpass1"})
    assert r.status_code == 200, r.text
    assert client.post("/api/auth/login", json={
        "username": "geeta", "password": "geeta123"}).status_code == 401
    assert client.post("/api/auth/login", json={
        "username": "geeta", "password": "newpass1"}).status_code == 200
