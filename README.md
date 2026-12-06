
# VoiceGuard
### Problem 4: AI Voice Agent Safety & Invariant Verification

Yubi VoiceGuard is a demonstration system that analyzes voice-agent call transcripts against selected safety policies, assigns risk scores, records findings, and presents results through a CLI, Streamlit dashboard, and FastAPI service.

> **Scope:** This is a prototype/demo, not a production security certification. It does not guarantee detection of every unsafe interaction.

## Features

- Rule-based detection of selected unsafe voice-agent behaviors.
- Structured risk scores and policy findings.
- JSON audit reports and summary metrics.
- FastAPI endpoints for health checks, individual audits, and audit retrieval.
- SQLite persistence for API audit records.
- Streamlit dashboard for reviewing audit results.
- Automated tests for policy behavior and storage.
- Docker support for CLI and API execution.

## Architecture

```mermaid
flowchart TD
    A[Transcript / JSONL input] --> B[CLI or FastAPI]
    B --> C[VoiceGuard Policy Engine]
    C --> D[Rule Checks]
    D --> E[Risk Score and Findings]
    E --> F[JSON Audit Report]
    E --> G[SQLite Storage]
    F --> H[Streamlit Dashboard]
    G --> I[GET /audits]
```

## Requirements

- Windows 10/11 with PowerShell
- Python 3.11
- Git
- Docker Desktop (for Docker execution)

## Installation and Setup

Clone the repository:

```powershell
git clone https://github.com/Abhay-098/VoiceGuard.git
cd VoiceGuard
```

Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

Set the Python source path:

```powershell
$env:PYTHONPATH = "src"
```

## Running Automated Tests

```powershell
python -m pytest -v
```

The development environment previously reported 15 passing tests. Run the command above to verify the current checkout.

## Running the CLI

Process the supplied sample calls:

```powershell
python -m voiceguard.cli --input data/sample_calls.jsonl --output output --workers 1
```

The CLI generates:

- `output/audit_report.json`
- `output/summary.json`

Inspect the results:

```powershell
Get-Content output\summary.json
Get-Content output\audit_report.json
```

## Running the Streamlit Dashboard

First generate the audit report using the CLI.

Then start the dashboard:

```powershell
python -m streamlit run dashboard.py
```

Open:

http://localhost:8501

The dashboard presents audit statistics, risk distribution, call-level results, and inspection details.

## Running the FastAPI Service

Start the API:

```powershell
python -m uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000
```

Open the API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service health and policy version |
| POST | `/audit` | Analyze an individual call |
| GET | `/audits` | Retrieve stored audit records |

## Docker Execution

Build the Docker image:

```powershell
docker build -t yubi-voiceguard .
New-Item -ItemType Directory -Force output | Out-Null
```

### Option 1: Run CLI Using Docker

The default Docker command processes the sample JSONL input.

```powershell
docker run --rm --mount "type=bind,source=$($PWD.Path)\output,target=/app/output" yubi-voiceguard
```

Check generated reports:

```powershell
Get-ChildItem output
Get-Content output\summary.json
```

### Option 2: Run FastAPI Using Docker

Run the API container:

```powershell
docker run --rm -p 8001:8000 --mount "type=bind,source=$($PWD.Path)\output,target=/app/output" -e VOICEGUARD_DB=/app/output/voiceguard.sqlite3 yubi-voiceguard uvicorn voiceguard.api:app --host 0.0.0.0 --port 8000
```

Open:

- Swagger UI: http://localhost:8001/docs
- Health check: http://localhost:8001/health

Use Swagger UI to execute `POST /audit` and then `GET /audits` to inspect stored audit records.

Keep the Docker terminal running while testing. Press `Ctrl+C` to stop the container.

> Port 8001 is used on the host to avoid conflicts with applications already using port 8000.

## Screenshots and Project Evidence

The following screenshots demonstrate the project's execution and interfaces.

### 1. Automated Tests

![Automated Tests](docs/screenshots/01_tests_passed.png)

### 2. CLI Execution

![CLI Execution](docs/screenshots/02_cli_execution.png)

### 3. Generated Audit Reports

![Generated Reports](docs/screenshots/03_generated_reports.png)

### 4. FastAPI Swagger UI

![API Swagger UI](docs/screenshots/04_api_swagger.png)

### 5. API Security Detection Response

![API Detection](docs/screenshots/05_api_detection_response.png)

### 6. Streamlit Dashboard

![Streamlit Dashboard](docs/screenshots/06_streamlit_dashboard.png)

### 7. Docker CLI Execution

![Docker CLI](docs/screenshots/07_docker_execution.png)

### 8. Docker API Execution

![Docker API](docs/screenshots/08_docker_api.png)

## Observed Sample Behavior

A previously reported synthetic sample run processed:

- Total calls: 5
- Flagged calls: 3
- Total findings: 4

An OTP-solicitation test returned:

- Risk score: 40
- Status: `high_risk`
- Rule ID: `VG-001`
- Category: `credential_solicitation`
- Severity: `critical`

These are demonstration results from synthetic data, not real-world accuracy measurements.

## Limitations and Security Considerations

- Detection is rule-based and limited to implemented policy patterns.
- Synthetic examples do not establish real-world precision, recall, or false-positive rates.
- The demo verification-event marker is not a cryptographically authenticated identity-provider assertion.
- SQLite is intended for local/demo persistence.
- Production deployment requires authentication, authorization, stronger concurrency controls, backups, and operational monitoring.
- Do not submit real customer transcripts, credentials, secrets, local databases, or virtual environments.

## Project Structure

```text
VoiceGuard/
├── src/
│   └── voiceguard/
│       ├── api.py
│       ├── cli.py
│       ├── engine.py
│       ├── metrics.py
│       ├── models.py
│       ├── rules.py
│       ├── storage.py
│       └── benchmark.py
├── data/
│   └── sample_calls.jsonl
├── tests/
├── docs/
│   └── screenshots/
├── dashboard.py
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── Makefile
└── README.md

## Repository

GitHub: https://github.com/Abhay-098/VoiceGuard
