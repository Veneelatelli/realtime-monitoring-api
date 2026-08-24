from datetime import datetime, timezone
from fastapi.testclient import TestClient


def test_ingest_telemetry_success(client: TestClient):
    client.post("/devices", json={"device_id": "dev-telem-01", "name": "Telemetry Node"})

    payload = {
        "device_id": "dev-telem-01",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": 36.6,
        "heart_rate": 72,
        "spo2": 98.5,
    }
    response = client.post("/telemetry", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["device_id"] == "dev-telem-01"
    assert data["temperature"] == 36.6
    assert data["heart_rate"] == 72
    assert data["spo2"] == 98.5


def test_ingest_telemetry_unregistered_device(client: TestClient):
    payload = {
        "device_id": "ghost-device",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": 37.0,
        "heart_rate": 75,
        "spo2": 99.0,
    }
    response = client.post("/telemetry", json=payload)
    assert response.status_code == 404
    assert "not registered" in response.json()["detail"].lower()


def test_ingest_telemetry_out_of_range_validation(client: TestClient):
    client.post("/devices", json={"device_id": "dev-range", "name": "Range Node"})

    # Temperature out of physical bounds (e.g. 100 C)
    bad_payload = {
        "device_id": "dev-range",
        "temperature": 100.0,
        "heart_rate": 72,
        "spo2": 98.0,
    }
    response = client.post("/telemetry", json=bad_payload)
    assert response.status_code == 422


def test_telemetry_history_and_latest(client: TestClient):
    client.post("/devices", json={"device_id": "dev-hist", "name": "History Node"})

    # Ingest 3 readings
    for hr in [70, 75, 80]:
        client.post("/telemetry", json={
            "device_id": "dev-hist",
            "temperature": 36.8,
            "heart_rate": hr,
            "spo2": 98.0,
        })

    # Latest reading
    res_latest = client.get("/devices/dev-hist/latest")
    assert res_latest.status_code == 200
    assert res_latest.json()["heart_rate"] == 80

    # History pagination
    res_hist = client.get("/devices/dev-hist/telemetry?limit=2&offset=0")
    assert res_hist.status_code == 200
    data = res_hist.json()
    assert data["total_count"] == 3
    assert len(data["items"]) == 2
