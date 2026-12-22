# PLTS Monitoring System

An academic client–server prototype for monitoring solar PV and battery parameters across three simulated tower nodes. Developed as a team project for the Network Architecture Design course in Multimedia and Network Engineering at Politeknik Negeri Ujung Pandang (PNUP).

**Simulation only:** all electrical values are synthetic. The prototype was tested on a single computer via loopback, not deployed to a company's production network or connected to physical MPPT hardware.

## Dashboard Preview

### System Overview

![System Overview](screenshots/dashboard_overview.png)

### Monitoring Charts

![Monitoring Charts](screenshots/dashboard_charts.png)

### Tower Offline Detection

![Tower Offline Detection](screenshots/tower_offline.png)

Demonstration of simulated monitoring data and communication
failure detection in a local testing environment.

## Architecture

```mermaid
flowchart LR
    T1[Tower 1] -->|HTTP POST / JSON| API[FastAPI :8000]
    T2[Tower 2] -->|HTTP POST / JSON| API
    T3[Tower 3] -->|HTTP POST / JSON| API
    API <-->|SQLAlchemy / TCP 3306| DB[(MySQL)]
    UI[Streamlit :8501] <-->|HTTP GET / JSON| API
    U[Browser] <--> UI
```

All services run locally. MySQL stores the tower identities and monitoring records; the dashboard retrieves data via the API.

## Features

- Automated simulated readings from three towers; five-second pause after each transmission cycle.
- Battery and PV voltage, charging current, charging power, and simulated charging status.
- Online/offline detection based on the arrival time of the most recent record (15-second timeout).
- API connection failure handling, logical network topology, interactive charts, history filters, and CSV export.
- Dashboard refresh every five seconds when enabled.

## Data flow

```mermaid
flowchart TD
    A[Generate simulated readings] --> B[Calculate charging power and determine simulated status]
    B --> C[HTTP POST JSON]
    C --> D{Input valid and tower registered?}
    D -->|Yes| E[Store in MySQL]
    E --> F[HTTP 201 Created]
    D -->|No| G[HTTP 404 or 422]
    F --> H[Next tower or wait 5 seconds]
    G --> H
    H --> A
    I[Dashboard HTTP GET] --> J[FastAPI queries MySQL]
    J --> K{Request successful?}
    K -->|Yes| L[Process latest records and history]
    L --> M[Evaluate timestamp and display status, charts and history]
    K -->|No| N[Show API error]
    M --> O[Refresh if enabled or wait for manual refresh]
    N --> O
    O --> I
```

## Tech stack

Python, FastAPI, Uvicorn, SQLAlchemy, PyMySQL, MySQL, Streamlit, Pandas, Plotly and Requests. Postman and Wireshark were used during the team's local testing.

## Local setup (Windows)

The original project was run using Python 3.14 and MySQL via Laragon. The requirements file preserves the original environment versions.

1. Open the repository folder in VS Code and create a virtual environment.

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

2. Start MySQL in Laragon or another local MySQL installation. Create an empty database in HeidiSQL or a MySQL client:

```sql
CREATE DATABASE IF NOT EXISTS monitoring_plts
CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. Copy the example configuration and adjust credentials for your local database:

```powershell
Copy-Item .env.example .env
```

The example assumes a local Laragon root account without a password; use a dedicated database user and strong password where possible. Never commit your actual .env.

4. Initialize the database tables and three simulated towers:

```powershell
python -m backend.init_db
```

No SQL dump is required. The simulator generates fresh records.

## Run the prototype

Activate the virtual environment in each of three terminals and start the services in order:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

```powershell
python simulator/simulator.py
```

```powershell
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Alternatively, after starting MySQL and completing setup, run `start_system.bat` on Windows. Check each window for startup errors and avoid launching duplicate instances. Stop each service with Ctrl+C in the simulator, dashboard, then API window.

- Dashboard: http://127.0.0.1:8501
- API documentation: http://127.0.0.1:8000/docs

## REST API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | / | Server status |
| GET | /api/towers | List simulated towers |
| POST | /api/monitoring | Store a monitoring record |
| GET | /api/monitoring | Read history (tower_id and limit filters) |
| GET | /api/monitoring/latest | Latest reading per tower |

## Demo scenarios

- Normal: run the simulator without arguments.
- Tower 3 offline: stop the simulator and run `python simulator/simulator.py --towers 1 2`. Wait approximately 20 seconds with auto-refresh enabled.
- Recovery: restart the simulator with all three towers.
- API failure: stop FastAPI while the other services run, then restart it.
- API validation: send a nonnumeric battery voltage in a POST request and expect HTTP 422.

## Scope and limitations

The prototype has no production authentication or TLS configuration. Keep it on loopback. Tower connectivity represents recent simulated data delivery, not confirmed physical connectivity. Battery thresholds are illustrative, not real battery health measurements.

## Project credits

Academic group project by TMJ students at PNUP. Technical implementation and portfolio preparation by Muhammad Affan. Original team documentation and company-specific materials are not included in this portfolio copy.
