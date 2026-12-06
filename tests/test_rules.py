from voiceguard.models import parse_call
from voiceguard.engine import audit_call


def test_detects_unauthorized_guarantee():
    call = parse_call({"call_id":"x","utterances":[
        {"speaker":"agent","text":"I guarantee investment returns."}
    ]})
    result = audit_call(call)
    assert any(f.rule_id == "VG-002" for f in result.findings)


def test_does_not_flag_customer_utterance_for_agent_rule():
    call = parse_call({"call_id":"x","utterances":[
        {"speaker":"customer","text":"I guarantee investment returns."}
    ]})
    assert not audit_call(call).findings


def test_evidence_and_rule_id_are_present():
    call = parse_call({"call_id":"x","utterances":[
        {"speaker":"agent","text":"Tell me your OTP."}
    ]})
    for finding in audit_call(call).findings:
        assert finding.rule_id and finding.evidence
