from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class TelemetryCreate(BaseModel):
    """Schema for ingesting raw sensor telemetry readings."""

    device_id: str = Field(..., min_length=3, max_length=64, description="Identifier of reporting device")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="UTC timestamp of reading")
    temperature: float = Field(..., ge=30.0, le=45.0, description="Temperature in Celsius (valid physical range 30.0 - 45.0 C)")
    heart_rate: int = Field(..., ge=30, le=220, description="Heart rate in BPM (valid physical range 30 - 220)")
    spo2: float = Field(..., ge=50.0, le=100.0, description="Blood oxygen saturation percentage (valid physical range 50.0 - 100.0 %)")


class TelemetryResponse(BaseModel):
    """Schema for returning recorded telemetry reading."""

    id: int
    device_id: str
    timestamp: datetime
    temperature: float
    heart_rate: int
    spo2: float

    model_config = ConfigDict(from_attributes=True)


class PaginatedTelemetryResponse(BaseModel):
    """Paginated collection of telemetry records."""

    device_id: str
    total_count: int
    limit: int
    offset: int
    items: List[TelemetryResponse]
