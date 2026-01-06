import pytest

@pytest.mark.anyio
async def test_create_and_get_ticket(client, client_headers):
    payload = {
        "title": "Login bug",
        "type": "bug",
        "priority": "P1",
        "description": "Cannot login with valid credentials",
    }

    r = await client.post("/tickets", json=payload, headers=client_headers)
    assert r.status_code == 201
    created = r.json()
    assert created["title"] == "Login bug"
    assert created["status"] == "open"
    assert created["due_at"] is not None
    ticket_id = created["id"]

    r2 = await client.get(f"/tickets/{ticket_id}", headers=client_headers)
    assert r2.status_code == 200
    got = r2.json()
    assert got["id"] == ticket_id


@pytest.mark.anyio
async def test_client_cannot_see_others_tickets(client, client_headers, agent_headers):
    r = await client.post("/tickets", json={
        "title": "Agent ticket",
        "type": "feature",
        "priority": "P3",
        "description": None,
    }, headers=agent_headers)
    assert r.status_code == 201
    ticket_id = r.json()["id"]
    r2 = await client.get(f"/tickets/{ticket_id}", headers=client_headers)
    assert r2.status_code == 403


@pytest.mark.anyio
async def test_list_filter_by_status(client, agent_headers):
    for title in ["T1", "T2"]:
        await client.post("/tickets", json={
            "title": title,
            "type": "feature",
            "priority": "P3",
            "description": None,
        }, headers=agent_headers)

    all_tickets = (await client.get("/tickets", headers=agent_headers)).json()
    tid = all_tickets[0]["id"]

    r = await client.patch(f"/tickets/{tid}", json={"status": "resolved"}, headers=agent_headers)
    assert r.status_code == 200

    only_resolved = (await client.get("/tickets", params={"status": "resolved"}, headers=agent_headers)).json()
    assert len(only_resolved) == 1
    assert only_resolved[0]["status"] == "resolved"


@pytest.mark.anyio
async def test_agent_can_update_priority_recomputes_due_at(client, agent_headers):
    r = await client.post("/tickets", json={
        "title": "SLA update",
        "type": "bug",
        "priority": "P4",
        "description": None,
    }, headers=agent_headers)
    assert r.status_code == 201
    ticket = r.json()
    tid = ticket["id"]
    old_due = ticket["due_at"]

    r2 = await client.patch(f"/tickets/{tid}", json={"priority": "P2"}, headers=agent_headers)
    assert r2.status_code == 200
    updated = r2.json()
    assert updated["priority"] == "P2"
    assert updated["due_at"] != old_due


@pytest.mark.anyio
async def test_client_cannot_update_priority_or_status(client, client_headers):
    r = await client.post("/tickets", json={
        "title": "Client ticket",
        "type": "feature",
        "priority": "P3",
        "description": None,
    }, headers=client_headers)
    tid = r.json()["id"]

    r2 = await client.patch(f"/tickets/{tid}", json={"priority": "P1"}, headers=client_headers)
    assert r2.status_code == 403

    r3 = await client.patch(f"/tickets/{tid}", json={"status": "resolved"}, headers=client_headers)
    assert r3.status_code == 403


@pytest.mark.anyio
async def test_delete_ticket_admin_only(client, agent_headers, admin_headers):
    r = await client.post("/tickets", json={
        "title": "To delete",
        "type": "feature",
        "priority": "P2",
        "description": None,
    }, headers=agent_headers)
    ticket_id = r.json()["id"]

    r2 = await client.delete(f"/tickets/{ticket_id}", headers=agent_headers)
    assert r2.status_code == 403

    r3 = await client.delete(f"/tickets/{ticket_id}", headers=admin_headers)
    assert r3.status_code == 204
