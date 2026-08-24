from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.device import DeviceCreate, DeviceResponse
from app.schemas.telemetry import PaginatedTelemetryResponse, TelemetryResponse
from app.schemas.status import DeviceStatusReport
from app.services.device_service import DeviceService
from app.services.telemetry_service import TelemetryService
from app.services.status_engine import StatusEngine

router = APIRouter(prefix="/devices", tags=["Devices"])


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def register_device(device_in: DeviceCreate, db: Session = Depends(get_db)):
    """Registers a new monitoring device."""
    try:
        return DeviceService.create_device(db, device_in)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))


@router.get("", response_model=List[DeviceResponse])
def list_devices(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Lists registered devices with pagination."""
    return DeviceService.list_devices(db, skip=skip, limit=limit)


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(device_id: str, db: Session = Depends(get_db)):
    """Retrieves metadata for a specific device."""
    device = DeviceService.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Device '{device_id}' not found.")
    return device


@router.get("/{device_id}/telemetry", response_model=PaginatedTelemetryResponse)
def get_device_telemetry_history(
    device_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """Retrieves paginated historical telemetry for a device."""
    device = DeviceService.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Device '{device_id}' not found.")

    items, total = TelemetryService.get_history(db, device_id, limit=limit, offset=offset)
    return PaginatedTelemetryResponse(
        device_id=device_id,
        total_count=total,
        limit=limit,
        offset=offset,
        items=[TelemetryResponse.model_validate(item) for item in items],
    )


@router.get("/{device_id}/latest", response_model=TelemetryResponse)
def get_latest_telemetry(device_id: str, db: Session = Depends(get_db)):
    """Retrieves the most recent telemetry reading from a device."""
    device = DeviceService.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Device '{device_id}' not found.")

    latest = TelemetryService.get_latest(db, device_id)
    if not latest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No telemetry readings found for device '{device_id}'.")
    return latest


@router.get("/{device_id}/status", response_model=DeviceStatusReport)
def get_device_status(device_id: str, db: Session = Depends(get_db)):
    """Computes real-time deterministic monitoring status for a device."""
    device = DeviceService.get_device(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Device '{device_id}' not found.")

    latest = TelemetryService.get_latest(db, device_id)
    return StatusEngine.evaluate(device_id=device_id, reading=latest)
