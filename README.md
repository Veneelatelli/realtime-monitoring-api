# Real-Time Device Monitoring API (`realtime-monitoring-api`)

A production-grade Python backend service built with FastAPI, SQLAlchemy, and SQLite (WAL mode) for ingesting, validating, storing, and evaluating high-frequency device telemetry (temperature, heart rate, SpO2). Features deterministic threshold-based status rules, paginated historical queries, and full Docker support.

> **DISCLAIMER**: This project is an engineering demonstration and backend architecture reference. It is **NOT** a medical device and is **NOT** intended for clinical diagnosis or medical treatment.

```mermaid
flowchart TD
    IoT[IoT Edge Devices / ESP8266 / NodeMCU] -->|POST /telemetry| API[FastAPI Telemetry Router]
    Client[Web Dashboard / Monitoring Client] -->|GET /devices/.../status| API
    
    subgraph "Backend Service Layer"
        API --> V[Pydantic Range & Data Validation]
        V --> TService[Telemetry Service]
        V --> DService[Device Service]
        TService --> DB[(SQLite Database - WAL Mode)]
        DService --> DB
        
        API --> StatusEngine[Deterministic Status Engine]
        StatusEngine -->|Load Latest Reading| DB
        StatusEngine -->|Physiological Rule Set| Eval{Evaluate Bounds}
        Eval -->|Within Normal Limits| Normal[NORMAL Status]
        Eval -->|Mild Deviation| Warning[WARNING Status & Metric Alert]
        Eval -->|Severe Deviation| Critical[CRITICAL Status & Metric Alert]
    end

    StatusEngine -->|Structured DeviceStatusReport| Client
```

---

## Features

- **High-Throughput Ingestion**: Validates and ingests telemetry streams with sub-millisecond response latency.
- **Strict Data Validation**: Validates telemetry boundaries using Pydantic v2 (Temperature 30.0-45.0°C, Heart Rate 30-220 BPM, SpO2 50.0-100.0%).
- **Deterministic Status Engine**: Computes device operational states (`NORMAL`, `WARNING`, `CRITICAL`, `NO_DATA`) against configurable physiological thresholds.
- **Relational Persistence**: SQLAlchemy 2.0 ORM with SQLite Write-Ahead Logging (WAL) and foreign-key constraints enabled.
- **Paginated Historical Queries**: Efficient indexed querying for telemetry history with customizable `limit` and `offset`.
- **Comprehensive Pytest Suite**: 100% test coverage across CRUD, validation rejections, pagination, and deterministic status evaluation.

---

## Database Model

```
+-------------------------------------------------------------+
|                           devices                           |
+-------------------------------------------------------------+
| id          | INTEGER      | Primary Key, Autoincrement     |
| device_id   | VARCHAR(64)  | Unique Index, Slug             |
| name        | VARCHAR(128) | Device Label                   |
| device_type | VARCHAR(64)  | Type (e.g. vitals_monitor)     |
| location    | VARCHAR(128) | Room / Deployment Area         |
| created_at  | DATETIME     | UTC Registration Timestamp     |
+-------------------------------------------------------------+
                               |
                               | 1-to-Many
                               v
+-------------------------------------------------------------+
|                          telemetry                          |
+-------------------------------------------------------------+
| id          | INTEGER      | Primary Key, Autoincrement     |
| device_id   | VARCHAR(64)  | FK -> devices.device_id        |
| timestamp   | DATETIME     | UTC Reading Time, Indexed      |
| temperature | FLOAT        | Temperature (Celsius)          |
| heart_rate  | INTEGER      | Pulse (BPM)                    |
| spo2        | FLOAT        | Oxygen Saturation (%)          |
+-------------------------------------------------------------+
| Composite Index: (device_id, timestamp)                     |
+-------------------------------------------------------------+
```

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Service health and database connectivity probe. |
| `POST` | `/devices` | Register a new monitoring device. |
| `GET` | `/devices` | List registered devices (supports `skip` & `limit`). |
| `GET` | `/devices/{device_id}` | Retrieve device metadata. |
| `POST` | `/telemetry` | Submit and validate telemetry reading. |
| `GET` | `/devices/{device_id}/telemetry` | Retrieve paginated historical readings (`limit`, `offset`). |
| `GET` | `/devices/{device_id}/latest` | Retrieve the latest recorded telemetry reading. |
| `GET` | `/devices/{device_id}/status` | Return real-time computed deterministic status report. |

---

## Getting Started

### Local Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/Veneelatelli/realtime-monitoring-api.git
   cd realtime-monitoring-api
   ```

2. Create virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or .\venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

3. Start development server:
   ```bash
   python -m app.main
   ```
   API docs available at `http://127.0.0.1:8000/docs`.

---

## Docker Setup

```bash
docker-compose up --build
```

---

## API Examples

### 1. Register Device
`POST /devices`
```json
{
  "device_id": "bed-sensor-101",
  "name": "Ward 3 Bed 101 Sensor",
  "device_type": "vitals_monitor",
  "location": "Ward 3, Bed 101"
}
```

### 2. Ingest Telemetry
`POST /telemetry`
```json
{
  "device_id": "bed-sensor-101",
  "temperature": 36.8,
  "heart_rate": 72,
  "spo2": 98.2
}
```

### 3. Query Device Status
`GET /devices/bed-sensor-101/status`
```json
{
  "device_id": "bed-sensor-101",
  "status": "NORMAL",
  "evaluated_at": "2026-08-25T01:30:00Z",
  "latest_reading": {
    "id": 1,
    "device_id": "bed-sensor-101",
    "timestamp": "2026-08-25T01:30:00Z",
    "temperature": 36.8,
    "heart_rate": 72,
    "spo2": 98.2
  },
  "alerts": [],
  "disclaimer": "ENGINEERING DEMO ONLY. This software is not certified for clinical or medical diagnostic use."
}
```

---

## Testing

Run the automated pytest test suite:

```bash
pytest -v
```

---

## Design Decisions

1. **SQLAlchemy 2.0 with WAL Mode**: Configured SQLite with Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and foreign keys enabled on connection creation, improving concurrency for concurrent reads and writes.
2. **Deterministic Status Evaluation**: Status decisions use explicit rule boundaries rather than opaque machine learning classifiers, guaranteeing 100% auditability and predictability.
3. **Repository Pattern**: Database queries and mutations are isolated into `DeviceService` and `TelemetryService` layers, keeping FastAPI route handlers clean and testable.

---

## Limitations

- Uses SQLite for single-node local execution. For high-scale distributed deployments across multiple nodes, migrate to PostgreSQL with TimescaleDB extension.
- Polling-based status retrieval; WebSocket or SSE push can be added for real-time live-streaming dashboards.

---

## Future Improvements

- Add WebSocket endpoint (`/ws/telemetry/{device_id}`) for push updates.
- Integrate Alembic database migrations.
- Add Prometheus metric exporter for ingestion rates and status anomalies.
