from datetime import datetime, timezone
from typing import List, Optional
from app.core.config import settings
from app.db.models import TelemetryModel
from app.schemas.status import DeviceHealthStatus, DeviceStatusReport, MetricAlert
from app.schemas.telemetry import TelemetryResponse


class StatusEngine:
    """
    Deterministic rule engine that classifies device readings into
    NORMAL, WARNING, or CRITICAL states based on configured physiological boundaries.
    """

    @classmethod
    def evaluate(cls, device_id: str, reading: Optional[TelemetryModel]) -> DeviceStatusReport:
        now = datetime.now(timezone.utc)
        if not reading:
            return DeviceStatusReport(
                device_id=device_id,
                status=DeviceHealthStatus.NO_DATA,
                evaluated_at=now,
                latest_reading=None,
                alerts=[
                    MetricAlert(
                        metric="telemetry",
                        value=0.0,
                        level=DeviceHealthStatus.NO_DATA,
                        message="No telemetry readings recorded for this device.",
                    )
                ],
            )

        alerts: List[MetricAlert] = []
        worst_level = DeviceHealthStatus.NORMAL

        # 1. Evaluate Temperature
        temp = reading.temperature
        if temp < settings.TEMP_WARNING_MIN or temp > settings.TEMP_WARNING_MAX:
            level = DeviceHealthStatus.CRITICAL
            msg = f"Critical temperature reading: {temp:.1f}°C (Safe range: {settings.TEMP_WARNING_MIN}-{settings.TEMP_WARNING_MAX}°C)"
            alerts.append(MetricAlert(metric="temperature", value=temp, level=level, message=msg))
            worst_level = level
        elif temp < settings.TEMP_NORMAL_MIN or temp > settings.TEMP_NORMAL_MAX:
            level = DeviceHealthStatus.WARNING
            msg = f"Elevated/Depressed temperature: {temp:.1f}°C (Normal range: {settings.TEMP_NORMAL_MIN}-{settings.TEMP_NORMAL_MAX}°C)"
            alerts.append(MetricAlert(metric="temperature", value=temp, level=level, message=msg))
            if worst_level != DeviceHealthStatus.CRITICAL:
                worst_level = level

        # 2. Evaluate Heart Rate
        hr = reading.heart_rate
        if hr < settings.HR_WARNING_MIN or hr > settings.HR_WARNING_MAX:
            level = DeviceHealthStatus.CRITICAL
            msg = f"Critical heart rate: {hr} BPM (Safe range: {settings.HR_WARNING_MIN}-{settings.HR_WARNING_MAX} BPM)"
            alerts.append(MetricAlert(metric="heart_rate", value=float(hr), level=level, message=msg))
            worst_level = DeviceHealthStatus.CRITICAL
        elif hr < settings.HR_NORMAL_MIN or hr > settings.HR_NORMAL_MAX:
            level = DeviceHealthStatus.WARNING
            msg = f"Abnormal heart rate: {hr} BPM (Normal range: {settings.HR_NORMAL_MIN}-{settings.HR_NORMAL_MAX} BPM)"
            alerts.append(MetricAlert(metric="heart_rate", value=float(hr), level=level, message=msg))
            if worst_level != DeviceHealthStatus.CRITICAL:
                worst_level = level

        # 3. Evaluate SpO2
        spo2 = reading.spo2
        if spo2 < settings.SPO2_WARNING_MIN:
            level = DeviceHealthStatus.CRITICAL
            msg = f"Critical hypoxia alert: SpO2 {spo2:.1f}% (Minimum threshold: {settings.SPO2_WARNING_MIN}%)"
            alerts.append(MetricAlert(metric="spo2", value=spo2, level=level, message=msg))
            worst_level = DeviceHealthStatus.CRITICAL
        elif spo2 < settings.SPO2_NORMAL_MIN:
            level = DeviceHealthStatus.WARNING
            msg = f"Low blood oxygen: SpO2 {spo2:.1f}% (Normal range: >={settings.SPO2_NORMAL_MIN}%)"
            alerts.append(MetricAlert(metric="spo2", value=spo2, level=level, message=msg))
            if worst_level != DeviceHealthStatus.CRITICAL:
                worst_level = level

        latest_schema = TelemetryResponse.model_validate(reading)

        return DeviceStatusReport(
            device_id=device_id,
            status=worst_level,
            evaluated_at=now,
            latest_reading=latest_schema,
            alerts=alerts,
        )
