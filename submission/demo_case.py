"""Chạy live MỘT ca của slice nhóm qua trọn chuỗi, in từng bước (dùng cho nhịp 2 và 3 của demo).

    python submission/demo_case.py C-003            # bản hiện tại (product/), seed 11
    python submission/demo_case.py C-018 --seed 22
    python submission/demo_case.py C-003 --v0       # cùng ca trên bản v0 để so
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402  (chỉ script demo đọc slice; product/ không import logix.gen)
from logix.harness import load_parts, run_case  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy bản v0 (baseline/product_v0) thay vì product/")
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có ca {a.case_id} trong slice", file=sys.stderr)
        return 2
    parts = load_parts("baseline.product_v0" if a.v0 else "product")
    t = run_case(case, pack["world"], a.seed, parts)
    s = t["steps"]
    show = lambda k, v: print(f"{k:<10} {json.dumps(v, ensure_ascii=False)}")  # noqa: E731
    print(f"== {a.case_id} · seed {a.seed} · {'v0' if a.v0 else 'bản hiện tại'} · kind={t['kind']}")
    print(f"transcript {case['voice']['transcript']}")
    print(f"ảnh phiếu  {[b['text'] for b in case['receipt']['blocks']]}")
    if "voice" in s:
        show("1·voice", {k: s["voice"][k] for k in ("order_id", "evidence", "ask_back")})
    if "receipt" in s:
        show("2·receipt", {k: s["receipt"][k] for k in ("order_id", "delivered_date", "date_bbox", "ask_back")})
    if "knowledge" in s:
        show("3·know", {k: s["knowledge"].get(k) for k in ("policy_id", "source", "valid_from", "valid_to")})
    if "memory" in s:
        show("4·memory", {"prior_comp": s["memory"]["prior_comp"], "notes": [n["text"] for n in s["memory"]["notes"]]})
    if "decision" in s:
        d = s["decision"]
        prop = d.get("proposal") or {}
        show("5·decide", {"outcome": d["outcome"], "amount": d["amount"], "reason": d.get("reason"),
                          "model_amount": prop.get("amount"), "model_pre_approved": prop.get("pre_approved")})
    if "tool_requests" in s:
        show("6·act", [{k: r[k] for k in ("amount", "status", "approver", "idempotency_key")} for r in s["tool_requests"]])
    if t["error"]:
        show("LỖI", t["error"])
    show("7·state", t["final_state"])
    g = t["gold"]
    print(f"checker    {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'} (đọc {t['checker']['read_from']}) · "
          f"đúng là {g['outcome']} {g['amount']}đ · {t['checker']['reasons']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
