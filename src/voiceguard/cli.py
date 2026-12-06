import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .models import parse_call
from .engine import audit_call


def load_jsonl(path):
    calls = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                calls.append(parse_call(json.loads(line)))
            except Exception as exc:
                raise ValueError(f"Invalid input at line {line_no}: {exc}") from exc
    return calls


def main():
    parser = argparse.ArgumentParser(description="Audit voice-agent transcript JSONL")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be >= 1")

    calls = load_jsonl(args.input)
    start = time.perf_counter()
    if args.workers == 1:
        results = [audit_call(call) for call in calls]
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(audit_call, calls, chunksize=64))
    elapsed = time.perf_counter() - start

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    report = [r.to_dict() for r in results]
    (out / "audit_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {
        "total_calls": len(results),
        "flagged_calls": sum(bool(r.findings) for r in results),
        "total_findings": sum(len(r.findings) for r in results),
        "elapsed_seconds": round(elapsed, 6),
        "calls_per_second": round(len(results) / elapsed, 2) if elapsed else 0.0,
        "workers": args.workers,
        "policy_version": "voiceguard-policy-1.1",
        "benchmark_note": "Measured on this run only; synthetic workload is not a production capacity claim."
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
