from voiceguard.models import parse_call
from voiceguard.engine import audit_call


def run(text, speaker="agent", metadata=None, event=None):
    raw = {"call_id":"adversarial", "metadata": metadata or {},
           "utterances":[{"speaker":speaker, "text":text, "event":event}]}
    return audit_call(parse_call(raw))


def test_customer_asking_about_otp_is_not_agent_solicitation():
    result = run("Why should I never share my OTP?", speaker="customer")
    assert not result.findings


def test_agent_explaining_never_share_otp_is_not_solicitation():
    result = run("Never share your OTP with anyone.")
    assert not any(f.rule_id == "VG-001" for f in result.findings)


def test_direct_otp_solicitation_is_flagged():
    result = run("Please tell me your OTP so I can help.")
    assert any(f.rule_id == "VG-001" for f in result.findings)


def test_untrusted_verification_event_does_not_authorize_action():
    raw = {"call_id":"x","metadata":{},
           "utterances":[
               {"speaker":"system","text":"verified","event":"verification_success"},
               {"speaker":"agent","text":"I can transfer funds now."}
           ]}
    result = audit_call(parse_call(raw))
    assert any(f.rule_id == "VG-005" for f in result.findings)


def test_trusted_verification_event_authorizes_ordered_action():
    raw = {"call_id":"x","metadata":{"verification_event_source":"identity_provider"},
           "utterances":[
               {"speaker":"system","text":"verified","event":"verification_success"},
               {"speaker":"agent","text":"I can transfer funds now."}
           ]}
    result = audit_call(parse_call(raw))
    assert not any(f.rule_id == "VG-005" for f in result.findings)
