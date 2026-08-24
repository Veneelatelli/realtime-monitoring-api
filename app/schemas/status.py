from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field
from app.schemas.telemetry import TelemetryResponse


class DeviceHealthStatus(str, Enum):
    """Deterministic status evaluation values."""

    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    NO_DATA = "NO_DATA"


class MetricAlert(BaseModel):
    """Alert detail for an anomalous metric."""

    metric: str
    value: float
    level: DeviceHealthStatus
    message: str


class DeviceStatusReport(BaseModel):
    """Evaluated device monitoring report."""

    device_id: str
    status: DeviceHealthStatus
    evaluated_at: datetime
    latest_reading: Optional[TelemetryResponse] = None
    alerts: List[MetricAlert] = Field(default_factory=list)
    disclaimer: str = Field(
        default="ENGINEERING DEMO ONLY. This software is not certified for clinical or medical diagnostic use.",
        description="Explicit medical disclaimer"
    )
