from typing import List, Optional
from sqlalchemy.orm import Session
from app.db.models import DeviceModel
from app.schemas.device import DeviceCreate


class DeviceService:
    @staticmethod
    def create_device(db: Session, device_in: DeviceCreate) -> DeviceModel:
        existing = db.query(DeviceModel).filter(DeviceModel.device_id == device_in.device_id).first()
        if existing:
            raise ValueError(f"Device with ID '{device_in.device_id}' already registered.")

        device = DeviceModel(
            device_id=device_in.device_id,
            name=device_in.name,
            device_type=device_in.device_type,
            location=device_in.location,
        )
        db.add(device)
        db.commit()
        db.refresh(device)
        return device

    @staticmethod
    def get_device(db: Session, device_id: str) -> Optional[DeviceModel]:
        return db.query(DeviceModel).filter(DeviceModel.device_id == device_id).first()

    @staticmethod
    def list_devices(db: Session, skip: int = 0, limit: int = 100) -> List[DeviceModel]:
        return db.query(DeviceModel).offset(skip).limit(limit).all()
