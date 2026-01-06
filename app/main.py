import logging
from fastapi import FastAPI
from apscheduler.schedulers.background import BackgroundScheduler
from app.api.tickets import router as tickets_router
from app.db.session import engine, SessionLocal
from app.db.models import Base
from app.services.sla_alerts import check_sla_alerts
from app.api.knowledge import router as knowledge_router
from app.api.users import router as users_router


logging.basicConfig(level=logging.INFO)
app = FastAPI(title="TP TMA", version="0.1.0")
scheduler = BackgroundScheduler()

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    # Job toutes les 2 minutes
    def job():
        db = SessionLocal()
        try:
            check_sla_alerts(db)
        finally:
            db.close()

    scheduler.add_job(job, "interval", minutes=2, id="sla_alerts", replace_existing=True)
    scheduler.start()


@app.on_event("shutdown")
def on_shutdown():
    if scheduler.running:
        scheduler.shutdown(wait=False)


@app.get("/health", tags=["health"])
def healthcheck():
    return {"status": "ok"}


app.include_router(tickets_router)
app.include_router(knowledge_router)
app.include_router(users_router)


