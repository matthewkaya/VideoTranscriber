from __future__ import annotations


def test_user_only_sees_own_workspaces(client, activated_token) -> None:
    create_response = client.post(
        "/api/v1/workspaces",
        json={
            "name": "Demo Workspace",
            "slug": "demo-workspace",
            "description": "Workspace for testing",
        },
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    assert create_response.status_code == 201

    list_response = client.get(
        "/api/v1/workspaces",
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["slug"] == "demo-workspace"


def test_project_endpoints_are_scoped_to_workspace(client, activated_token) -> None:
    workspace_response = client.post(
        "/api/v1/workspaces",
        json={
            "name": "Scoped Workspace",
            "slug": "scoped-workspace",
            "description": "Scoped workspace",
        },
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    workspace_id = workspace_response.json()["id"]

    project_response = client.post(
        "/api/v1/projects",
        json={
            "workspace_id": workspace_id,
            "name": "Creator Project",
            "slug": "creator-project",
            "description": "Wizard project",
            "source_type": "youtube",
        },
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    assert project_response.status_code == 201

    project_id = project_response.json()["id"]
    detail_response = client.get(
        f"/api/v1/projects/{workspace_id}/{project_id}",
        headers={"Authorization": f"Bearer {activated_token}"},
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["workspace_id"] == workspace_id
