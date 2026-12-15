"""ST2 · So có cặp bản trước ST2 (commit ae6aaff) với bản hiện tại, trên cùng manifest.

Chạy sau `python run.py all`:
    python stretch/st2_compare.py
Đọc stretch/traces_before_st2.jsonl (trace bản trước ST2) và results/traces_after.jsonl (bản hiện tại),
ghi results/st2_compare.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from starter.attribution import failure_table  # noqa: E402
from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402


def load(p: Path) -> list[dict]:
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def model_disagreements(traces: list[dict]) -> int:
    return sum(1 for t in traces if not ((t["steps"].get("decision") or {}).get("model_check") or {"agrees": True})["agrees"])


def main() -> int:
    before = load(LAB / "stretch" / "traces_before_st2.jsonl")
    after = load(LAB / "results" / "traces_after.jsonl")
    sha_before = json.loads((LAB / "stretch" / "before_st2_meta.json").read_text(encoding="utf-8"))["manifest_sha256"]
    sha_after = json.loads((LAB / "results" / "cp2_chain.json").read_text(encoding="utf-8"))["manifest_sha256"]
    frozen = (LAB / "data" / "my_slice" / "manifest.sha256").read_text(encoding="utf-8").strip()
    sb, sa = summarize_runs(before), summarize_runs(after)
    keep = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd",
            "latency_p50_ms", "latency_p95_ms")
    out = {
        "before_st2": {k: sb[k] for k in keep} | {"labels": failure_table(before)},
        "after_st2": {k: sa[k] for k in keep} | {"labels": failure_table(after),
                                                 "model_disagreements": model_disagreements(after)},
        "compare": compare_runs(sb, sa, sha_before, sha_after, frozen),
    }
    (LAB / "results" / "st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
