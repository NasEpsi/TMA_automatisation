import logging

logger = logging.getLogger("tma.notifications")


def notify_sla_soon(ticket_id: int, priority: str, due_at_iso: str) -> None:
    logger.warning("[SLA ALERT] ticket=%s priority=%s due_at=%s", ticket_id, priority, due_at_iso)
