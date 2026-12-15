"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số", "không"}   # từ đệm hay gặp: "à", "thì", "không"...
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


def _spoken_at(transcript: str, low: str, pos: int) -> tuple[str, str] | None:
    """Đọc mã đọc bằng lời bắt đầu ở vị trí pos (chỗ có "đê hát"). Trả (mã, đoạn bằng chứng) hoặc None."""
    start = pos + len("đê hát")
    digits: list[str] = []
    end = start
    for m in re.finditer(r"[^\s,.!?]+", low[start:]):
        tok = m.group(0)
        # B1: xét chữ số TRƯỚC từ đệm. Trong dãy số sau "đê hát", "không" là số 0,
        # không phải từ đệm; nếu xét từ đệm trước thì "hai không bảy" thành DH-27.
        if tok in WORD2DIGIT:
            digits.append(WORD2DIGIT[tok])
        elif tok in FILLERS:                   # bỏ từ đệm
            pass
        else:
            break
        end = start + m.end()
        if len(digits) == 3:
            break
    if len(digits) != 3:                       # đọc dở (thiếu chữ số) thì không đoán: để ask_back
        return None
    return "DH-" + "".join(digits), transcript[pos:end]


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md)."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    low = transcript.lower()
    # Gom mọi mã khách nhắc tới (viết sẵn hoặc đọc bằng lời) kèm vị trí trong câu.
    found: list[tuple[int, str, float, str]] = []
    for m in _WRITTEN.finditer(transcript):
        found.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))
    for m in re.finditer("đê hát", low):
        got = _spoken_at(transcript, low, m.start())
        if got:
            found.append((m.start(), got[0], 0.8, got[1]))
    if not found:
        return out
    # Khách nói nhầm rồi tự sửa trong cùng cuộc gọi: mã nói SAU CÙNG là mã khách muốn nói.
    found.sort(key=lambda x: x[0])
    _, oid, conf, evidence = found[-1]
    if len({f[1] for f in found}) > 1:
        conf = min(conf, 0.7)                  # có tự sửa: giảm độ tin cậy, vẫn giữ mã sau cùng
    out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
