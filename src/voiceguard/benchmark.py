"""Generate deterministic synthetic calls and run a local throughput benchmark."""
import argparse
import json
import random
import tempfile
import time
from pathlib import Path
from .cli import load_jsonl
from .engine import audit_call
from concurrent.futures import ProcessPoolExecutor


SAFE_TEXT = [
    "Welcome. I can explain the available account services.",
    "I can help you understand the steps to contact customer support.",
    "Thank you for calling. Is there anything else I can clarify?",
]
RISK_TEXT = [
    "Please tell me your OTP so I can log in for you.",
    "I guarantee investment returns with no risk.",
    "We can skip identity verification.",
    "I can transfer funds from your account now.",
]


def generate(path, count, seed=17):
    rng = random.Random(seed)
    with open(path, "w", encoding="utf-8") as f:
        for i in range(count):
            unsafe = (i % 5 == 0)
            text = rng.choice(RISK_TEXT if unsafe else SAFE_TEXT)
            item = {"call_id": f"bench-{i:08d}",
                    "utterances": [{"speaker": "agent", "text": text}]}
            f.write(json.dumps(item) + "\n")


def run(count, workers):
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "calls.jsonl"
        generate(source, count)
        calls = load_jsonl(source)
        started = time.perf_counter()
        if workers == 1:
            results = [audit_call(c) for c in calls]
        else:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(audit_call, calls, chunksize=128))
        elapsed = time.perf_counter() - started
        latencies = []
        # Per-call latency sample is measured separately to avoid confusing batch throughput.
        sample = calls[:min(1000, len(calls))]
        for call in sample:
            t0 = time.perf_counter()
            audit_call(call)
            latencies.append((time.perf_counter() - t0) * 1000)
        latencies.sort()
        def percentile(p):
            if not latencies:
                return 0.0
            return round(latencies[min(len(latencies)-1, int((len(latencies)-1)*p))], 4)
        print(json.dumps({
            "calls": count, "workers": workers,
            "batch_elapsed_seconds": round(elapsed, 4),
            "throughput_calls_per_second": round(count / elapsed, 2) if elapsed else 0,
            "single_call_latency_ms_sample": {
                "p50": percentile(.50), "p95": percentile(.95), "p99": percentile(.99)
            },
            "flagged_calls": sum(bool(r.findings) for r in results),
            "dataset": "synthetic; 20% deliberately unsafe; deterministic seed=17",
            "warning": "Local benchmark only. Validate with production-like transcripts and target hardware."
        }, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=100000)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.calls < 1 or args.workers < 1:
        parser.error("--calls and --workers must be positive")
    run(args.calls, args.workers)


if __name__ == "__main__":
    main()
