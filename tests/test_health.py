import pytest

@pytest.mark.anyio
async def test_healthcheck(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
