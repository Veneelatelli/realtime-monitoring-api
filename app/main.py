from fastapi import FastAPI
from app.api import devices, telemetry, health
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.session import Base, engine

setup_logging()

# Auto-create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Real-Time IoT Device Telemetry Ingestion & Deterministic Monitoring Service",
)

app.include_router(health.router)
app.include_router(devices.router)
app.include_router(telemetry.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
