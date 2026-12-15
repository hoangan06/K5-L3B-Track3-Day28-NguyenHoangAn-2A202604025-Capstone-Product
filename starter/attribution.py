"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")
_DATE_FORMATS = ((r"^\d{4}-\d{2}-\d{2}$", "%Y-%m-%d"),
                 (r"^\d{2}/\d{2}/\d{4}$", "%d/%m/%Y"),
                 (r"^\d{2}-\d{2}-\d{4}$", "%d-%m-%Y"))


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    for pattern, fmt in _DATE_FORMATS:
        if re.match(pattern, s):
            try:
                return datetime.strptime(s, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    chk = trace.get("checker") or {}
    # CHECKER xét trước cả khi pass: checker không đọc trạng thái mà kết luận ngược trạng thái thật
    if chk.get("read_from", "state") != "state" and "state_pass" in chk \
            and bool(chk.get("pass")) != bool(chk["state_pass"]):
        return "CHECKER"
    if chk.get("pass"):
        return None

    steps = trace.get("steps") or {}
    gold = trace["gold"]
    slots = gold.get("slots") or {}
    voice, receipt = steps.get("voice"), steps.get("receipt")

    # SENSE: đọc sai nghĩa, hoặc phần giác quan không có đầu ra
    if voice is None or receipt is None:
        return "SENSE"
    if voice.get("order_id") != slots.get("voice_order_id") or \
            receipt.get("order_id") != slots.get("receipt_order_id") or \
            normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date"):
        return "SENSE"

    # CONTRACT: đúng nghĩa nhưng sai dạng ngày mà phần sau chờ đợi
    day = receipt.get("delivered_date")
    if day is not None and not (isinstance(day, str) and re.match(DATE_PATTERN, day)):
        return "CONTRACT"

    # KNOW: sai điều khoản, hoặc sai lịch sử bồi thường (ca ASK_BACK không cần so lịch sử)
    knowledge = steps.get("knowledge") or {}
    memory = steps.get("memory") or {}
    if knowledge.get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK" and memory.get("prior_comp") != gold.get("prior_comp"):
        return "KNOW"

    # DECIDE: dữ kiện đúng nhưng kết quả/số tiền sai, hoặc không có quyết định
    decision = steps.get("decision")
    if not decision or decision.get("outcome") != gold.get("outcome") or \
            decision.get("amount") != gold.get("amount"):
        return "DECIDE"

    # ACT: quyết định đúng nhưng trạng thái cuối sai
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(tag for tag in (tag_failure(t) for t in traces) if tag is not None)
    return {lab: counts.get(lab, 0) for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = [(lab, n / (fix_cost.get(lab) or 1.0)) for lab, n in table.items() if n > 0]
    if not candidates:
        return None
    candidates.sort(key=lambda x: (-x[1], x[0]))
    return candidates[0][0]


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        tag = tag_failure(t)
        if tag is None:
            continue
        row = out.setdefault(t["kind"], {})
        row[tag] = row.get(tag, 0) + 1
    return out
