from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .models import parse_call
from .engine import audit_call
from .storage import save_audit, get_recent_audits

app = FastAPI(title="Yubi VoiceGuard API", version="0.2.0")


class UtteranceIn(BaseModel):
    speaker: str
    text: str
    timestamp: str | None = None
    event: str | None = None


class CallIn(BaseModel):
    call_id: str = Field(min_length=1, max_length=200)
    utterances: list[UtteranceIn]
    metadata: dict = {}


@app.get("/health")
def health():
    return {"status": "ok", "policy_version": "voiceguard-policy-1.1"}


@app.get("/audits")
def audits(limit: int = 50):
    return get_recent_audits(max(1, min(limit, 500)))


@app.post("/audit")
def audit(payload: CallIn):
    try:
        call = parse_call(payload.model_dump())
        result = audit_call(call)
        save_audit(result)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return result.to_dict()
