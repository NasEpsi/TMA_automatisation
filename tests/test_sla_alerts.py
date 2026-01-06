import pytest
from datetime import datetime, timedelta

from app.services.sla_alerts import check_sla_alerts
from app.db.models import Ticket, User
from tests.conftest import TestingSessionLocal


def test_check_sla_alerts_triggers_notification(monkeypatch):
    db = TestingSessionLocal()

    u = User(email="tmp@test.com", role="client", password_hash="x")
    db.add(u)
    db.commit()
    db.refresh(u)

    now = datetime.utcnow()
    t = Ticket(
        title="SLA soon",
        type="bug",
        priority="P1",
        status="open",
        description=None,
        requester_id=u.id,
        assignee_id=None,
        due_at=now + timedelta(hours=1),
        closed_at=None,
    )
    db.add(t)
    db.commit()
    db.refresh(t)

    calls = {"count": 0}

    def fake_notify(ticket_id: int, priority: str, due_at_iso: str):
        calls["count"] += 1

    monkeypatch.setattr("app.services.sla_alerts.notify_sla_soon", fake_notify)

    n = check_sla_alerts(db, now=now)
    assert n == 1
    assert calls["count"] == 1

    db.close()
