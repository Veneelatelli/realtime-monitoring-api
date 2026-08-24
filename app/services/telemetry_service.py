from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.db.models import DeviceModel, TelemetryModel
from app.schemas.telemetry import TelemetryCreate


class TelemetryService:
    @staticmethod
    def record_telemetry(db: Session, telemetry_in: TelemetryCreate) -> TelemetryModel:
        device = db.query(DeviceModel).filter(DeviceModel.device_id == telemetry_in.device_id).first()
        if not device:
            raise KeyError(f"Device '{telemetry_in.device_id}' is not registered.")

        reading = TelemetryModel(
            device_id=telemetry_in.device_id,
            timestamp=telemetry_in.timestamp,
            temperature=telemetry_in.temperature,
            heart_rate=telemetry_in.heart_rate,
            spo2=telemetry_in.spo2,
        )
        db.add(reading)
        db.commit()
        db.refresh(reading)
        return reading

    @staticmethod
    def get_latest(db: Session, device_id: str) -> Optional[TelemetryModel]:
        return (
            db.query(TelemetryModel)
            .filter(TelemetryModel.device_id == device_id)
            .order_by(TelemetryModel.timestamp.desc())
            .first()
        )

    @staticmethod
    def get_history(
        db: Session,
        device_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[TelemetryModel], int]:
        query = db.query(TelemetryModel).filter(TelemetryModel.device_id == device_id)
        total = query.count()
        items = query.order_by(TelemetryModel.timestamp.desc()).offset(offset).limit(limit).all()
        return items, total
