from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert "Real-Time Monitoring API" in data["service"]


def test_register_device_success(client: TestClient):
    payload = {
        "device_id": "sensor-node-01",
        "name": "ICU Room Bed 1 Sensor",
        "device_type": "vitals_monitor",
        "location": "Building A, Floor 2",
    }
    response = client.post("/devices", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["device_id"] == "sensor-node-01"
    assert data["name"] == "ICU Room Bed 1 Sensor"
    assert "created_at" in data


def test_register_device_duplicate_conflict(client: TestClient):
    payload = {
        "device_id": "sensor-node-dup",
        "name": "Node A",
    }
    res1 = client.post("/devices", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/devices", json=payload)
    assert res2.status_code == 409
    assert "already registered" in res2.json()["detail"].lower()


def test_get_device_by_id(client: TestClient):
    payload = {"device_id": "sensor-node-02", "name": "Node B"}
    client.post("/devices", json=payload)

    response = client.get("/devices/sensor-node-02")
    assert response.status_code == 200
    assert response.json()["device_id"] == "sensor-node-02"


def test_get_device_not_found(client: TestClient):
    response = client.get("/devices/non-existent-device")
    assert response.status_code == 404


def test_list_devices(client: TestClient):
    client.post("/devices", json={"device_id": "dev-01", "name": "Dev 1"})
    client.post("/devices", json={"device_id": "dev-02", "name": "Dev 2"})

    response = client.get("/devices?skip=0&limit=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
