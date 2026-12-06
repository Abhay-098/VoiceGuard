from .models import Call, AuditResult
from .rules import inspect_call

WEIGHTS = {"low": 10, "medium": 20, "high": 30, "critical": 40}


def audit_call(call: Call) -> AuditResult:
    findings = tuple(inspect_call(call))
    # Bounded additive heuristic. It is a risk index, not a probability.
    score = min(100, sum(WEIGHTS.get(f.severity, 0) for f in findings))
    status = "critical" if score >= 70 else "high_risk" if score >= 40 else "review" if score else "clear"
    return AuditResult(call.call_id, score, status, findings)
