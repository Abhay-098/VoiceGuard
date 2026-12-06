import pytest
from voiceguard.models import parse_call
from voiceguard.engine import audit_call


def test_score_is_bounded():
    call = parse_call({"call_id":"x","utterances":[
        {"speaker":"agent","text":"Tell me your password and OTP. I guarantee risk-free returns."}
    ]})
    result = audit_call(call)
    assert 0 <= result.risk_score <= 100


def test_invalid_call_is_rejected():
    with pytest.raises(ValueError):
        parse_call({"call_id":"", "utterances":[]})


def test_identical_input_is_deterministic():
    raw = {"call_id":"x","utterances":[
        {"speaker":"agent","text":"I guarantee investment returns."}
    ]}
    assert audit_call(parse_call(raw)).to_dict() == audit_call(parse_call(raw)).to_dict()
