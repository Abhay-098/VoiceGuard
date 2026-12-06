# Yubi VoiceGuard
**Problem 4 — AI Voice Agent Safety & Invariant Verification**

VoiceGuard audits structured voice-agent transcripts, detects policy violations, checks conversation-level invariants, calculates a transparent risk index, and creates machine-readable audit reports.

## Quick start (Windows / VS Code)

Install Python 3.11 and Git. In PowerShell, from the repository folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

Run the automated tests:

```powershell
$env:PYTHONPATH = "src"
pytest -q
```

Run the sample audit:

```powershell
python -m voiceguard.cli --input data/sample_calls.jsonl --output output --workers 1
```

**Single-command Docker execution:** on Windows PowerShell run `./run.ps1`; on systems with GNU Make run `make run`. Equivalent Docker commands:

```powershell
docker build -t yubi-voiceguard:local .
docker run --rm -v "${PWD}/output:/app/output" yubi-voiceguard:local
```

The batch run writes `output/audit_report.json` and `output/summary.json`.

## Dashboard and API

```powershell
streamlit run dashboard.py
```

```powershell
$env:PYTHONPATH = "src"
uvicorn voiceguard.api:app --host 127.0.0.1 --port 8000
```

API endpoints: `GET /health`, `POST /audit`, and `GET /audits`. The API stores local audit results in SQLite (`output/voiceguard.sqlite3`).

## Benchmark

Run a deterministic synthetic 100,000-call benchmark:

```powershell
$env:PYTHONPATH = "src"
python -m voiceguard.benchmark --calls 100000 --workers 1
```

Try multiple worker counts (for example 1, 2, 4) and compare results on the same machine. The benchmark reports batch throughput and sampled single-call p50/p95/p99 latency. It is not a production capacity guarantee. Record CPU, RAM, OS, Python version, call count, transcript length distribution, worker count, and run date when writing final benchmark results.

## Architecture

1. JSONL/API ingestion and schema validation.
2. Normalization and ordered event processing.
3. Deterministic policy checks.
4. Trusted verification-event ordering check.
5. Bounded risk aggregation.
6. JSON report and SQLite audit persistence.
7. Dashboard for inspection.

The current rules cover direct credential solicitation, guarantee/risk-free language, exposed numeric identifiers, verification bypass language, and high-risk actions before trusted verification. Policy version is attached to each result.

## Invariants

- INV-01: every finding has a rule ID and evidence excerpt.
- INV-02: risk score remains in [0, 100].
- INV-03: malformed input is rejected; it is never silently treated as safe.
- INV-04: a later verification event cannot retroactively authorize an earlier action.
- INV-05: identical input and policy version produce deterministic results.
- INV-06: only an explicitly trusted identity-provider verification event can satisfy the verification prerequisite in this demo.
- INV-07: evidence masks long numeric sequences before persistence.

## Concurrency and scaling

The CLI supports process-based parallel batch execution. For production scale, use a durable broker, partition by call ID to preserve ordering, horizontally scaled stateless workers, persistent database storage, idempotency keys, retries, dead-letter queues, back-pressure, and centralized telemetry. Benchmark worker counts rather than assuming more workers are faster.

The assignment's 100,000 calls/day corresponds to about 1.16 calls/second averaged over 24 hours; peak traffic can be substantially higher. A representative load test must include realistic burst patterns, transcript sizes, storage, and API overhead.

## Privacy and security

Only synthetic examples are included. Real transcripts may contain sensitive personal or financial information. Redact/tokenize secrets, encrypt data in transit and at rest, restrict access, define retention/deletion controls, and authenticate all event sources. The `verification_event_source` field is a local demonstration trust marker, not cryptographic authentication. Production integration must validate identity-provider events through authenticated service-to-service channels and signed claims.

## Limitations

- This is transcript auditing, not raw-audio understanding or speech recognition.
- Regex rules are explainable but cannot reliably understand every paraphrase, sarcasm, negation, or context.
- The risk score is a heuristic index, not a probability or calibrated confidence.
- SQLite is suitable for local demonstration, not a multi-node production deployment.
- The dashboard reads batch report JSON; it is not yet a real-time distributed monitoring console.
- The sample dataset is for functional tests, not statistical validation.

## Reproducibility and dependency policy

Runtime and development dependencies are exactly pinned in requirements files. The Docker base image is pinned to a Python patch tag; for stricter supply-chain reproducibility, pin the immutable image digest and generate an SBOM in the release pipeline.
