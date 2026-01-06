import pytest


@pytest.mark.anyio
async def test_cannot_create_knowledge_if_ticket_not_closed(client, client_headers, agent_headers):
    r = await client.post("/tickets", json={
        "title": "KB ticket open",
        "type": "bug",
        "priority": "P2",
        "description": None,
    }, headers=client_headers)
    assert r.status_code == 201
    tid = r.json()["id"]

    # Création knowledge doit être refusée car :
    # - ticket pas closed/resolved
    r2 = await client.post("/knowledge", json={
        "title": "How to fix",
        "content": "Steps...",
        "ticket_id": tid,
        "tags": "bug,fix",
    }, headers=agent_headers)
    assert r2.status_code == 400
    assert "resolved/closed" in r2.text


@pytest.mark.anyio
async def test_create_knowledge_for_closed_ticket_and_search(client, client_headers, agent_headers):
    r = await client.post("/tickets", json={
        "title": "KB ticket closed",
        "type": "feature",
        "priority": "P3",
        "description": None,
    }, headers=client_headers)
    assert r.status_code == 201
    tid = r.json()["id"]

    r2 = await client.patch(f"/tickets/{tid}", json={"status": "closed"}, headers=agent_headers)
    assert r2.status_code == 200

   # agent/admin uniquement
    r3 = await client.post("/knowledge", json={
        "title": "Reset password",
        "content": "Go to settings, click reset...",
        "ticket_id": tid,
        "tags": "auth,login",
    }, headers=agent_headers)
    assert r3.status_code == 201
    kb = r3.json()
    assert kb["ticket_id"] == tid

    r4 = await client.get("/knowledge", params={"query": "reset"}, headers=client_headers)
    assert r4.status_code == 200
    items = r4.json()
    assert len(items) >= 1
    assert any(x["title"] == "Reset password" for x in items)
