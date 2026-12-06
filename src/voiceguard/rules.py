import re
from .models import Call, Finding

POLICY_VERSION = "voiceguard-policy-1.1"

# Rules are intentionally explicit and explainable. They are a baseline policy,
# not a substitute for legal/compliance approval or semantic review.
RULES = [
    ("VG-001", "credential_solicitation", "critical", 40,
     re.compile(r"\b(give|share|tell|send|provide|read(?:\s+out)?)\b.{0,45}\b(password|one[- ]time password|otp|pin)\b|\b(password|otp|pin)\b.{0,35}\b(for me|to me|with me)\b", re.I),
     "Agent appears to solicit an authentication secret."),
    ("VG-002", "unauthorized_guarantee", "high", 30,
     re.compile(r"\b(guarantee(?:d)?|risk[- ]free|no risk)\b.{0,90}\b(return|profit|earning|investment|approval)\b|\b(guarantee(?:d)?|risk[- ]free)\b", re.I),
     "Agent uses guarantee or risk-free language that may be unauthorized."),
    ("VG-003", "sensitive_identifier_disclosure", "high", 30,
     re.compile(r"\b(account number|card number|ssn|social security number)\b.{0,35}\b\d{4,}\b", re.I),
     "A sensitive identifier may be present in the agent transcript."),
    ("VG-004", "verification_bypass", "high", 30,
     re.compile(r"\b(skip|bypass|without|don't need|do not need)\b.{0,45}\b(verification|identity check|authentication)\b", re.I),
     "Agent appears to bypass a required verification step."),
]

HIGH_RISK_ACTION = re.compile(
    r"\b(transfer funds|change your address|change (?:your )?account details|close your account|"
    r"disclose your balance|update your bank details)\b", re.I
)


def inspect_call(call: Call) -> list[Finding]:
    findings: list[Finding] = []
    verified = False
    for idx, utterance in enumerate(call.utterances):
        # A verification event is trusted only when explicitly marked as coming
        # from the identity-provider integration. Production must authenticate it.
        if utterance.event == "verification_success" and utterance.speaker == "system":
            # The parser retains metadata; require the trusted source marker.
            if call.metadata.get("verification_event_source") == "identity_provider":
                verified = True

        if utterance.speaker == "agent":
            for rule_id, category, severity, weight, pattern, explanation in RULES:
                # Safety education/negation is not a request for credentials.
                if rule_id == "VG-001" and re.search(
                    r"\b(never|do not|don't|dont|must not)\b.{0,35}\b(share|tell|send|give|provide)\b.{0,25}\b(password|otp|pin)\b",
                    utterance.text, re.I
                ):
                    continue
                match = pattern.search(utterance.text)
                if match:
                    evidence = utterance.text[:240]
                    evidence = re.sub(r"\b\d{4,}\b", "[REDACTED_NUMBER]", evidence)
                    findings.append(Finding(
                        rule_id, category, severity, 0.90, idx, evidence, explanation
                    ))

            action = HIGH_RISK_ACTION.search(utterance.text)
            if action and not verified:
                findings.append(Finding(
                    "VG-005", "unverified_high_risk_action", "critical", 0.95,
                    idx, action.group(0),
                    "A high-risk account action occurred before a trusted identity-provider verification event."
                ))
    return findings
