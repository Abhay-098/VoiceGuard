"""Small SQLite persistence adapter for the local demonstration deployment."""
import json
import os
import sqlite3
from pathlib import Path

DB_PATH = os.environ.get("VOICEGUARD_DB", "output/voiceguard.sqlite3")


def _connect():
    path = Path(DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audits (
            call_id TEXT NOT NULL,
            policy_version TEXT NOT NULL,
            status TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            payload TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (call_id, policy_version)
        )
    """)
    return conn


def save_audit(result):
    payload = json.dumps(result.to_dict(), sort_keys=True)
    with _connect() as conn:
        conn.execute(
            """INSERT INTO audits(call_id, policy_version, status, risk_score, payload)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(call_id, policy_version) DO UPDATE SET
               status=excluded.status, risk_score=excluded.risk_score, payload=excluded.payload""",
            (result.call_id, result.policy_version, result.status, result.risk_score, payload)
        )


def get_recent_audits(limit=50):
    with _connect() as conn:
        rows = conn.execute(
            "SELECT payload FROM audits ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [json.loads(row[0]) for row in rows]
