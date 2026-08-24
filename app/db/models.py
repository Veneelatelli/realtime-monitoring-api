from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.db.session import Base


class DeviceModel(Base):
    """Registered device database record."""

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(128), nullable=False)
    device_type = Column(String(64), default="vitals_monitor", nullable=False)
    location = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    telemetry_records = relationship(
        "TelemetryModel",
        back_populates="device",
        cascade="all, delete-orphan",
        order_by="desc(TelemetryModel.timestamp)",
    )


class TelemetryModel(Base):
    """Telemetry reading database record."""

    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    device_id = Column(String(64), ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    temperature = Column(Float, nullable=False)
    heart_rate = Column(Integer, nullable=False)
    spo2 = Column(Float, nullable=False)

    device = relationship("DeviceModel", back_populates="telemetry_records")

    __table_args__ = (
        Index("ix_device_timestamp", "device_id", "timestamp"),
    )
