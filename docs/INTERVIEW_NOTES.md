# Interview Preparation Notes: Real-Time Monitoring API

This document provides technical background, design rationale, data flow, failure modes, and interview questions for the `realtime-monitoring-api` project.

---

## 1. What the Project Does
`realtime-monitoring-api` is a backend service built with Python, FastAPI, and SQLAlchemy that ingests, validates, stores, and monitors continuous sensor telemetry (temperature, heart rate, SpO2). It enforces range validations, stores time-series data with composite indexing, and computes deterministic health status indicators (`NORMAL`, `WARNING`, `CRITICAL`, `NO_DATA`) based on configurable physiological rules.

---

## 2. Why This Architecture Was Chosen
- **FastAPI**: Asynchronous request handling provides low latency for telemetry ingestion with automatic Pydantic validation and OpenAPI documentation.
- **Service & Repository Separation**: Clear separation between API route handlers, business logic (`StatusEngine`, `DeviceService`), and data-access layers (`TelemetryService`) ensures modularity and testability.
- **SQLAlchemy 2.0 with SQLite WAL**: Enables lightweight local execution without external service dependencies, while enabling Write-Ahead Logging (`PRAGMA journal_mode=WAL`) to allow concurrent reads during write operations.

---

## 3. Important Files
- `app/api/devices.py` & `app/api/telemetry.py`: REST endpoint handlers for device management and telemetry streams.
- `app/db/models.py`: SQLAlchemy database models with relational cascades and composite indices `(device_id, timestamp)`.
- `app/schemas/`: Pydantic models validating data types, string patterns, and physiological ranges.
- `app/services/status_engine.py`: Deterministic status calculation logic with alert classification.
- `app/core/config.py`: Environment-based configuration for thresholds, pagination bounds, and database URLs.

---

## 4. End-to-End Data Flow
1. IoT client or simulation submits `POST /telemetry` with sensor metrics.
2. Pydantic validates data types and physiological bounds (e.g. temp 30.0-45.0°C, SpO2 50-100%).
3. `TelemetryService.record_telemetry` checks foreign key existence of `device_id` and persists the record to SQLite.
4. Monitoring dashboard calls `GET /devices/{id}/status`.
5. `StatusEngine.evaluate` retrieves the latest reading from SQLite, compares metrics against configured thresholds, aggregates alerts, and returns the status report.

---

## 5. Hardest Technical Problems & Solutions
- **SQLite Concurrency & Locking**:
  - *Problem*: Standard SQLite connections lock the entire database during write transactions, causing `database is locked` errors during concurrent telemetry ingestion.
  - *Solution*: Configured SQLite connection hook with `PRAGMA journal_mode=WAL` (Write-Ahead Logging) and `check_same_thread=False`, allowing concurrent readers and single writer without thread blocking.
- **Time-Series Query Performance**:
  - *Problem*: History and latest reading queries slow down as table size grows linearly.
  - *Solution*: Added composite database index `Index("ix_device_timestamp", "device_id", "timestamp")` to enable fast index-only scans for latest readings and paginated history.

---

## 6. Alternatives Considered
- **Time-Series NoSQL (InfluxDB / MongoDB)**:
  - *Rejected*: For a local/educational project, requiring an external InfluxDB daemon adds deployment friction. SQLite with composite indexing provides great performance with zero external setup.

---

## 7. Common Failure Scenarios & Handling
- **Unregistered Device Telemetry**: Returns `404 Not Found` with message `Device '<id>' is not registered.`
- **Duplicate Device ID Registration**: Catches duplicate slug and returns `409 Conflict`.
- **Out-of-Physical-Range Sensor Malfunctions**: Pydantic validation rejects malformed metrics with `422 Unprocessable Entity`.

---

## 8. How Tests Work
- Uses `pytest` with `TestClient` and an in-memory SQLite database (`sqlite:///:memory:`).
- Dependency override on `get_db` ensures complete test isolation between runs.
- Verifies registration, conflict errors, telemetry ingestion, range validations, pagination, and status calculations across all 4 status states (`NORMAL`, `WARNING`, `CRITICAL`, `NO_DATA`).

---

## 9. How to Scale the System
- **Database Migration**: Switch connection URL to PostgreSQL with TimescaleDB hypertable partitioning by timestamp.
- **Buffering Layer**: Ingest telemetry into Redis Streams or Apache Kafka to buffer bursts before writing in batches to long-term storage.
- **Caching Latest Status**: Cache device latest readings in Redis to make `/status` queries \(O(1)\) memory lookups without hitting the relational database.

---

## 10. 5 Likely Interview Questions and Concise Answers

### Q1: How do you ensure high query performance when fetching telemetry history?
**Answer**: "We created a composite database index on `(device_id, timestamp)`. This allows the query planner to filter by device and sort by timestamp in descending order using an efficient B-tree index scan rather than a full table scan."

### Q2: Why did you choose a deterministic status engine over an ML model?
**Answer**: "In critical monitoring systems, deterministic rule engines provide 100% predictable, auditable, and transparent alerts with zero inference latency and no risk of model drift or hallucinations on edge cases."

### Q3: How do you handle SQLite database locking under concurrent writes?
**Answer**: "We enable Write-Ahead Logging via `PRAGMA journal_mode=WAL` on SQLite connection initialization. In WAL mode, changes are written to a separate WAL log, allowing concurrent readers to read without blocking writers."

### Q4: How does the service protect against invalid sensor data?
**Answer**: "We use Pydantic field validators with strict numeric bounds (`ge` and `le`) that reflect plausible physical sensor ranges (e.g. Temperature between 30.0°C and 45.0°C). Any out-of-range or malformed payload is rejected at the API boundary with HTTP 422."

### Q5: How would you architect this system to handle 50,000 devices sending telemetry every second?
**Answer**: "I would place a distributed message broker (such as Kafka or AWS Kinesis) in front of the persistence layer. Telemetry endpoints would acknowledge receipt immediately and push to a topic. Batch consumer workers would drain the topic and execute bulk inserts into a partitioned time-series database (e.g. PostgreSQL with TimescaleDB) while updating real-time state in Redis."
