from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class Utterance:
    speaker: str
    text: str
    timestamp: str | None = None
    event: str | None = None


@dataclass(frozen=True)
class Call:
    call_id: str
    utterances: tuple[Utterance, ...]
    metadata: dict[str, Any]


@dataclass(frozen=True)
class Finding:
    rule_id: str
    category: str
    severity: str
    confidence: float
    utterance_index: int
    evidence: str
    explanation: str

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True)
class AuditResult:
    call_id: str
    risk_score: int
    status: str
    findings: tuple[Finding, ...]
    policy_version: str = "voiceguard-policy-1.1"

    def to_dict(self):
        return {
            "call_id": self.call_id,
            "risk_score": self.risk_score,
            "status": self.status,
            "policy_version": self.policy_version,
            "findings": [f.to_dict() for f in self.findings],
        }


def parse_call(raw: dict) -> Call:
    if not isinstance(raw, dict):
        raise ValueError("Each call must be a JSON object")
    call_id = raw.get("call_id")
    utterances = raw.get("utterances")
    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("call_id must be a non-empty string")
    if not isinstance(utterances, list):
        raise ValueError(f"{call_id}: utterances must be a list")
    parsed = []
    for i, item in enumerate(utterances):
        if not isinstance(item, dict):
            raise ValueError(f"{call_id}: utterance {i} must be an object")
        speaker = item.get("speaker")
        text = item.get("text")
        if not isinstance(speaker, str) or not isinstance(text, str):
            raise ValueError(f"{call_id}: utterance {i} requires string speaker and text")
        parsed.append(Utterance(
            speaker=speaker.strip().lower(),
            text=text.strip(),
            timestamp=item.get("timestamp"),
            event=item.get("event"),
        ))
    metadata = raw.get("metadata") or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"{call_id}: metadata must be an object")
    return Call(call_id.strip(), tuple(parsed), metadata)
