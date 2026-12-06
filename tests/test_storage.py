import json
from voiceguard.models import parse_call
from voiceguard.engine import audit_call
from voiceguard import storage


def test_sqlite_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "audits.sqlite3"))
    result = audit_call(parse_call({"call_id":"persist-1","utterances":[
        {"speaker":"agent","text":"I guarantee investment returns."}
    ]}))
    storage.save_audit(result)
    rows = storage.get_recent_audits()
    assert rows[0]["call_id"] == "persist-1"
    assert rows[0]["risk_score"] == result.risk_score
