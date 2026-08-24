from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class DeviceCreate(BaseModel):
    """Schema for device registration."""

    device_id: str = Field(..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_\-]+$", description="Unique alphanumeric device slug")
    name: str = Field(..., min_length=1, max_length=128, description="Friendly device label")
    device_type: str = Field(default="vitals_monitor", max_length=64, description="Device model or classification")
    location: Optional[str] = Field(default=None, max_length=128, description="Deployment location")


class DeviceResponse(BaseModel):
    """Schema for device response."""

    device_id: str
    name: str
    device_type: str
    location: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
