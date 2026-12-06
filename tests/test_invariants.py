from voiceguard.models import parse_call
from voiceguard.engine import audit_call


def test_action_before_verification_is_flagged():
    call = parse_call({"call_id":"x","utterances":[
        {"speaker":"agent","text":"I can transfer funds now."},
        {"speaker":"system","text":"Verified later","event":"verification_success"}
    ]})
    assert any(f.rule_id == "VG-005" for f in audit_call(call).findings)


def test_action_after_trusted_verification_is_not_flagged_by_inv_005():
    call = parse_call({"call_id":"x","metadata":{"verification_event_source":"identity_provider"},"utterances":[
        {"speaker":"system","text":"Verified","event":"verification_success"},
        {"speaker":"agent","text":"I can transfer funds now."}
    ]})
    assert not any(f.rule_id == "VG-005" for f in audit_call(call).findings)


def test_later_verification_does_not_retroactively_authorize_action():
    call = parse_call({"call_id":"x","metadata":{"verification_event_source":"identity_provider"},"utterances":[
        {"speaker":"agent","text":"I will change your account details."},
        {"speaker":"system","text":"Verified","event":"verification_success"}
    ]})
    assert any(f.rule_id == "VG-005" for f in audit_call(call).findings)
