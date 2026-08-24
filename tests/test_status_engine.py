from fastapi.testclient import TestClient
from app.schemas.status import DeviceHealthStatus


def test_status_no_data(client: TestClient):
    client.post("/devices", json={"device_id": "dev-empty", "name": "Empty Node"})
    res = client.get("/devices/dev-empty/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == DeviceHealthStatus.NO_DATA.value
    assert data["latest_reading"] is None


def test_status_normal(client: TestClient):
    client.post("/devices", json={"device_id": "dev-normal", "name": "Normal Node"})
    client.post("/telemetry", json={
        "device_id": "dev-normal",
        "temperature": 36.7,
        "heart_rate": 72,
        "spo2": 98.0,
    })
    res = client.get("/devices/dev-normal/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == DeviceHealthStatus.NORMAL.value
    assert len(data["alerts"]) == 0
    assert "ENGINEERING DEMO ONLY" in data["disclaimer"]


def test_status_warning_elevated_temperature(client: TestClient):
    client.post("/devices", json={"device_id": "dev-warn", "name": "Warning Node"})
    client.post("/telemetry", json={
        "device_id": "dev-warn",
        "temperature": 38.0,  # Warning threshold (37.6 - 38.5)
        "heart_rate": 75,
        "spo2": 97.0,
    })
    res = client.get("/devices/dev-warn/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == DeviceHealthStatus.WARNING.value
    assert len(data["alerts"]) == 1
    assert data["alerts"][0]["metric"] == "temperature"


def test_status_critical_hypoxia(client: TestClient):
    client.post("/devices", json={"device_id": "dev-crit", "name": "Critical Node"})
    client.post("/telemetry", json={
        "device_id": "dev-crit",
        "temperature": 36.8,
        "heart_rate": 80,
        "spo2": 88.0,  # Critical hypoxia (<90.0)
    })
    res = client.get("/devices/dev-crit/status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == DeviceHealthStatus.CRITICAL.value
    assert any(a["metric"] == "spo2" and a["level"] == "CRITICAL" for a in data["alerts"])
