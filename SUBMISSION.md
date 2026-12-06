# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Full Name]  
**Institution & Roll Identifier:** [College Name | Roll Number]  
**GitHub Repository Link:** [Repository URL]  
**Target Commit Hash:** [7-to-40 character SHA]

## 1. Problem Definition
Build a framework to continuously audit autonomous voice-agent conversations for policy violations and safety breaches. The assignment specifies a scale of 100,000 daily calls. This repository implements a transcript-auditing baseline and a benchmark harness; capacity must be demonstrated on the target evaluation environment.

## 2. Solution Approach with use case
Structured transcripts enter through JSONL or REST API. VoiceGuard validates and orders utterances, applies deterministic policy checks, verifies trusted identity-check ordering, calculates a bounded risk index, and emits findings with rule IDs and evidence. A compliance analyst can inspect flagged calls through the dashboard.

Trade-off: deterministic rules are explainable and testable for mandatory boundaries but have limited semantic recall. Contextual AI may be added as a separately evaluated advisory layer and must never suppress hard-rule findings.

## 3. User Interface Design
A Streamlit dashboard displays call counts, flagged calls, risk distribution, call-level findings, and evidence. The REST API supports integration with external voice-agent platforms.

## 4. System Architecture & Technical Approach
Python, FastAPI, Pydantic, a deterministic policy engine, process-based batch workers, SQLite local audit persistence, and Streamlit form the baseline. Rules detect credential solicitation, guarantee language, exposed numeric identifiers, verification bypass, and high-risk account actions before trusted verification. Every finding records rule ID, category, severity, confidence estimate, utterance index, evidence, and explanation.

## 5. Invariants, Concurrency & Edge Conditions
INV-01 every finding has evidence and a rule ID. INV-02 risk score is in [0,100]. INV-03 malformed input is rejected. INV-04 later verification cannot authorize an earlier action. INV-05 identical input and policy version yield deterministic output. INV-06 only a trusted identity-provider event satisfies verification in the demonstration. INV-07 numeric evidence is masked. Tests cover safe/unsafe cases, role separation, verification ordering/trust, malformed inputs, score bounds, and persistence.

## 6. Empirical Benchmarks & Performance Metrics
On the available hosted execution environment (Python 3.13; CPU model/RAM not captured), a 100,000-call deterministic synthetic engine-only run completed in 1.1746 s at 85,132.91 calls/s. The sampled single-call latency was p50 0.0106 ms, p95 0.0119 ms, and p99 0.0340 ms. Dataset: 100,000 short calls, 20% deliberately unsafe, deterministic seed 17. This excludes JSONL parsing, network/API overhead, database persistence, and real transcript variation; it is not a production capacity claim or the target Windows machine's result. Re-run on the submission environment and record hardware/OS. Evaluate precision, recall, and F1 on a separately human-labelled test set.

## 7. Trade-Off Analysis & Scalability Limits
Regex rules prioritize explainability over broad semantic recall. Process workers support CPU parallelism but add serialization and process overhead. SQLite is local-only. At 10× scale, use a durable broker, per-call partition ordering, horizontally scaled workers, production database, idempotent retries, back-pressure, dead-letter handling, and centralized observability. Likely baseline bottlenecks are regex evaluation, process overhead, and local persistence.

## 8. AI Assistance Audit Log (Mandatory)
**Tools used:** OpenAI ChatGPT (GPT-6) for architecture, code drafting, and test design; Python and pytest for execution and verification.  
**Flawed AI output and correction:** An initial negation guard for the credential-solicitation rule used doubled backslashes inside a raw regular-expression string (`\\b`), so the expression matched a literal backslash rather than a word boundary. The adversarial test for the safe warning “Never share your OTP with anyone” exposed the false positive. The pattern was corrected to use `\b`; the full test suite then passed (15 tests). A separate test also exposed that the verification-order fixture needed the trusted identity-provider source marker; the engine was kept fail-closed and the fixture was corrected to reflect the trust boundary.
