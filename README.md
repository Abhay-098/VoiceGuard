# Yubi VoiceGuard
**AI Voice Agent Safety & Invariant Verification**

Yubi VoiceGuard is a demonstration system that analyzes voice-agent call transcripts against selected safety policies, assigns risk scores, records findings, and exposes results through a command-line interface (CLI), a Streamlit dashboard, and a FastAPI service.

> **Scope:** This is a prototype/demo. It is not a production security certification and does not guarantee detection of every unsafe interaction.

## Features

- Rule-based checks for selected unsafe voice-agent behaviors.
- Structured risk scores and policy findings.
- JSON audit reports and summary metrics.
- FastAPI endpoints for health checks, individual audits, and stored audit retrieval.
- SQLite persistence for API audit records.
- Streamlit dashboard for reviewing audit output.
- Automated tests for policy behavior and storage.
- Docker image supporting both CLI and API execution.

## Architecture

```mermaid
flowchart TD
    A[Transcript / JSONL input] --> B[CLI or FastAPI]
    B --> C[VoiceGuard policy engine]
    C --> D[Rule checks]
    D --> E[Risk score and findings]
    E --> F[JSON audit report]
    E --> G[SQLite storage via API]
    F --> H[Streamlit dashboard]
    G --> I[GET /audits]
```

## Requirements

- Windows 10/11 with PowerShell (commands below use PowerShell syntax).
- Python 3.11.
- Docker Desktop (only for Docker execution).
- Git (for cloning and version control).

## Local setup

```powershell
git clone https://github.com/Abhay-098/VoiceGuard.git
cd VoiceGuard

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt

$env:PYTHONPATH = "src"
```

If PowerShell blocks script activation, use:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Run automated tests

```powershell
$env:PYTHONPATH = "src"
python -m pytest -q
```

The development run previously reported **15 passed**. Re-run the tests on the commit being submitted and use the newly observed result as the authoritative result.

## Run a sample CLI audit

```powershell
$env:PYTHONPATH = "src"
python -m voiceguard.cli --input data/sample_calls.jsonl --output output
```

`--output` is a directory. The CLI writes:
- `output\audit_report.json`
- `output\summary.json`

Inspect the output:
```powershell
Get-Content .\output\audit_report.json
Get-Content .\output\summary.json
```

## Run the Streamlit dashboard

First generate the sample report using the CLI command above. Then run:

```powershell
python -m streamlit run dashboard.py
```

Open [http://localhost:8501](http://localhost:8501). If the dashboard asks for an input/report path, select `output\audit_report.json`.

## Run the API locally

```powershell
$env:PYTHONPATH = "src"
python -m uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000
```

Open:
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

Main endpoints:
- `GET /health` — service health and policy version.
- `POST /audit` — analyze one call.
- `GET /audits` — retrieve stored audit records.

## Docker

Build the image from the repository root:

```powershell
docker build -t yubi-voiceguard .
New-Item -ItemType Directory -Force output | Out-Null
```

### Option A: Run the CLI in Docker

The Dockerfile's default command runs the sample JSONL audit and writes reports to `/app/output`. Mount the local `output` folder so the generated reports remain on the host:

```powershell
docker run --rm --mount "type=bind,source=$($PWD.Path)\output,target=/app/output" yubi-voiceguard
```

Check the generated files:
```powershell
Get-ChildItem .\output
Get-Content .\output\summary.json
```

### Option B: Run the FastAPI service in Docker

The API listens on container port `8000`. This command publishes it on host port `8001` and mounts the output folder for SQLite persistence:

```powershell
docker run --rm -p 8001:8000 --mount "type=bind,source=$($PWD.Path)\output,target=/app/output" -e VOICEGUARD_DB=/app/output/voiceguard.sqlite3 yubi-voiceguard uvicorn voiceguard.api:app --host 0.0.0.0 --port 8000
```

Open:
- Swagger UI: [http://localhost:8001/docs](http://localhost:8001/docs)
- Health check: [http://localhost:8001/health](http://localhost:8001/health)

Use Swagger UI to call `POST /audit`, then `GET /audits` to verify that the audit record was stored. Keep the Docker terminal open while testing the API. Stop the container with `Ctrl+C`.

> If host port `8000` is already occupied, use the documented host port `8001` mapping above. The container still listens on port `8000`.

## Screenshots and test evidence

Place genuine screenshots captured from your running application in `docs/screenshots/`. See [`docs/EVIDENCE_CAPTURE.md`](docs/EVIDENCE_CAPTURE.md) for the required capture list and suggested filenames.

| Evidence | Screenshot |
|---|---|
| Streamlit dashboard | `docs/screenshots/01-dashboard.png` |
| API health response | `docs/screenshots/02-api-health.png` |
| API audit response | `docs/screenshots/03-api-audit.png` |
| Automated tests | `docs/screenshots/04-pytest.png` |
| Docker CLI run | `docs/screenshots/05-docker-cli.png` |
| Docker API run | `docs/screenshots/06-docker-api.png` |

Screenshots are intentionally not fabricated or pre-filled. Add the actual captures before submission.

## Observed sample behavior

A previously reported synthetic sample run processed 5 calls, with 3 flagged calls and 4 findings. One OTP-solicitation test returned risk score `40`, status `high_risk`, and finding `VG-001` (`credential_solicitation`, critical severity). These are example results from the supplied synthetic data, not real-world accuracy measurements.

## Limitations and security notes

- Detection is rule-based and limited to the implemented policy patterns.
- Synthetic examples do not establish real-world precision, recall, or false-positive rates.
- The demo verification-event marker is not a cryptographically authenticated identity-provider assertion.
- SQLite is used for local/demo persistence; production deployment needs additional concurrency, backup, migration, and operational controls.
- Add authentication and authorization before exposing API endpoints beyond a trusted local environment.
- Do not submit real customer transcripts, secrets, local databases, virtual environments, or generated output folders.

## Project structure

```text
VoiceGuard/
├── src/voiceguard/       # policy engine, CLI, API, storage, metrics
├── data/                 # synthetic sample inputs
├── tests/                # automated tests
├── docs/
│   └── screenshots/      # genuine evidence screenshots
├── dashboard.py          # Streamlit UI
├── Dockerfile
├── requirements.txt
├── requirements-dev.txt
├── Makefile
└── README.md
```
