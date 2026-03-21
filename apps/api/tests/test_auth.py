from __future__ import annotations


def test_non_whitelisted_user_is_blocked(client) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "blocked@example.com",
            "password": "ChangeMe123!",
        },
    )
    assert response.status_code == 403


def test_whitelisted_user_can_activate_and_fetch_profile(client, activated_token) -> None:
    profile_response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == "admin@example.com"
