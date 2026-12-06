
# Problem 4: AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Abhay Kumar  
**Institution & Roll Identifier:** Vellore Institute of Technology, Vellore | 23BCE0635  
**GitHub Repository Link:** https://github.com/Abhay-098/VoiceGuard  
**Target Commit Hash:** `5f741b041659b8664dcbbc270a76f6afed84103e`

## 1. Problem Definition

AI voice agents operating in sensitive domains such as banking and customer support can introduce security and policy risks. These include soliciting OTPs or passwords, making unauthorized guarantees, disclosing sensitive identifiers, bypassing verification, and executing high-risk actions prematurely.

The problem is to develop an auditable safety-monitoring system that evaluates voice-agent conversations against predefined policies, identifies violations, assigns risk levels, and produces traceable findings.

## 2. Solution Approach with Use Case

VoiceGuard implements a rule-based policy evaluation and auditing pipeline.

**User workflow:**
1. Submit conversation transcripts through JSONL input or the REST API.
2. The system processes individual utterances.
3. The policy engine evaluates utterances against safety rules.
4. Violations generate findings containing rule IDs, severity, confidence, and evidence.
5. The engine calculates a risk score and classifies the conversation.
6. Audit results are exported as JSON or persisted through the API.
7. Users inspect results through the Streamlit dashboard or API.

**Decision trade-offs:**
- Rule-based detection was selected over an ML classifier for deterministic behaviour, explainability, and lower computational overhead.
- JSONL supports simple batch processing without requiring a message broker.
- SQLite provides lightweight persistence without additional infrastructure.
- FastAPI and Streamlit provide accessible API and visualization interfaces.

## 3. User Interface Design

The project provides two interfaces:

- **Streamlit Dashboard:** Displays audit summaries, risk classifications, and policy findings.
- **FastAPI Swagger UI:** Enables users to submit audit requests, inspect responses, and retrieve stored records.

The interfaces separate interaction from policy evaluation, allowing the core engine to operate independently.

## 4. System Architecture & Technical Approach

The architecture contains a CLI, FastAPI backend, policy engine, rule definitions, SQLite storage, and Streamlit dashboard.

**Domain formulation:**

For a conversation containing utterances \(U=\{u_1,\ldots,u_n\}\), each policy rule evaluates an utterance and produces a finding when a violation is detected.

The overall risk score is represented as:

\[
R=\min(R_{\max},\sum_{i=1}^{n}\sum_{j=1}^{m}w_j f_j(u_i))
\]

where \(f_j(u_i)\) represents the contribution of rule \(j\) for utterance \(i\), and \(w_j\) represents its configured risk weight.

The engine classifies conversations using configured risk thresholds.

**Implementation choices:**
- Python provides rapid development and maintainable rule definitions.
- Dictionary-based structured models support audit records and findings.
- JSONL enables sequential, memory-efficient batch input.
- Rule evaluation provides predictable and explainable decisions.
- SQLite provides persistent audit storage.
- FastAPI, Pydantic, and Uvicorn support validated API processing.
- Pytest and HTTPX support automated testing.
- Docker provides reproducible application packaging.

## 5. Invariants, Concurrency & Edge Conditions

Key design requirements include:
- Every generated finding must reference an identifiable policy rule.
- Risk scores must remain within configured limits.
- Missing or malformed inputs must not be silently treated as verified.
- Audit results must preserve the associated call identifier.
- High-risk actions before trusted verification must be flagged.
- API audit records must be persisted for subsequent retrieval.

Testing covers credential solicitation, adversarial inputs, verification-related violations, storage operations, and API functionality.

The current verification event is a demonstration marker, not cryptographic identity authentication. Production-grade concurrency guarantees have not been established.

## 6. Empirical Benchmarks & Performance Metrics

Observed development results:

| Metric | Result |
|---|---:|
| Automated tests passed | 15 |
| Sample conversations processed | 5 |
| Flagged conversations | 3 |
| Total findings | 4 |
| Policy version | 1.1 |

A representative OTP solicitation test produced a risk score of 40, `high_risk` classification, critical severity, and 0.9 confidence.

**Environment:** Windows PowerShell, Python 3.11.9, local virtual environment, Docker Desktop. The sample dataset is synthetic.

These results demonstrate functional validation, not statistically established real-world detection accuracy. Precision, recall, latency percentiles, and production throughput have not been independently established.

## 7. Trade-Off Analysis & Scalability Limits

Rule-based processing improves explainability but can miss indirect or context-dependent violations. SQLite simplifies deployment but becomes a persistence bottleneck under concurrent, high-volume workloads.

At 10× workload, likely bottlenecks include synchronous database writes, API request processing, and repeated rule evaluation.

Proposed improvements:
- Introduce PostgreSQL for concurrent persistent storage.
- Use asynchronous processing and message queues for high-volume ingestion.
- Add indexed audit queries and database connection pooling.
- Optimize rule matching through compiled patterns and shared preprocessing.
- Introduce semantic detection for context-dependent violations.

## 8. AI Assistance Audit Log (Mandatory)

**AI utility used:** OpenAI ChatGPT (GPT-6), for implementation guidance, debugging, documentation, test planning, and architecture review.

**Observed issue:** During development, the policy version was inconsistent: several components used `voiceguard-policy-1.1`, while the Pydantic model default remained `voiceguard-policy-1.0`.

**Diagnosis and correction:** The mismatch was identified during review. The default in `models.py` was updated to `voiceguard-policy-1.1`, followed by application health-check and automated test verification.

AI assistance was used as a development aid; implementation decisions and test results were checked against the running application. No claim of fully autonomous AI-generated implementation is made.
