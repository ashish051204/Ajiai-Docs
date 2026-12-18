def auth(token):
    return {"Authorization": f"Bearer {token}"}

def test_create_update_and_reopen_document(client, register_user):
    token = register_user(client, "Alex", "alex@example.com")
    created = client.post("/api/documents", json={"title": "Project notes"}, headers=auth(token))
    assert created.status_code == 201
    doc_id = created.json()["id"]
    updated = client.patch(f"/api/documents/{doc_id}", json={"content": "<h2>Plan</h2><p>Ship it</p>"}, headers=auth(token))
    assert updated.status_code == 200
    reopened = client.get(f"/api/documents/{doc_id}", headers=auth(token))
    assert "<h2>Plan</h2>" in reopened.json()["content"]

def test_shared_editor_can_edit_but_non_member_cannot_read(client, register_user):
    owner = register_user(client, "Alex", "alex@example.com")
    guest = register_user(client, "Sam", "sam@example.com")
    stranger = register_user(client, "Jo", "jo@example.com")
    doc = client.post("/api/documents", json={"title": "Shared"}, headers=auth(owner)).json()
    share = client.post(f"/api/documents/{doc['id']}/share", json={"email": "sam@example.com", "permission": "editor"}, headers=auth(owner))
    assert share.status_code == 201
    assert client.patch(f"/api/documents/{doc['id']}", json={"content": "<p>Updated</p>"}, headers=auth(guest)).status_code == 200
    assert client.get(f"/api/documents/{doc['id']}", headers=auth(stranger)).status_code == 404

def test_viewer_cannot_edit(client, register_user):
    owner = register_user(client, "Alex", "alex@example.com")
    viewer = register_user(client, "Sam", "sam@example.com")
    doc = client.post("/api/documents", json={"title": "Read only"}, headers=auth(owner)).json()
    client.post(f"/api/documents/{doc['id']}/share", json={"email": "sam@example.com", "permission": "viewer"}, headers=auth(owner))
    response = client.patch(f"/api/documents/{doc['id']}", json={"content": "<p>Hack</p>"}, headers=auth(viewer))
    assert response.status_code == 403


def test_import_markdown_creates_formatted_document(client, register_user):
    token = register_user(client, "Alex", "alex@example.com")
    response = client.post(
        "/api/documents/import",
        headers=auth(token),
        files={"file": ("meeting-notes.md", "# Meeting\n\n- Decisions\n- Next steps", "text/markdown")},
    )
    assert response.status_code == 201
    assert response.json()["title"] == "meeting-notes"
    assert "<h1>Meeting</h1>" in response.json()["content"]
    assert "<ul>" in response.json()["content"]
