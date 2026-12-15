"""Quyết định: model đề xuất, code quyết (Ngày 16 + model C-M2)."""
from __future__ import annotations

from datetime import date

from logix import mock_model
from logix.world import APPROVAL_LIMIT_VND, entitlement


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    v, r = voice.get("order_id"), receipt.get("order_id")
    if v and r and v != r:
        return None, "mã đơn giọng nói và phiếu giao khác nhau"
    oid = v or r
    return oid, "" if oid else "thiếu mã đơn"


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    oid, why = resolve_order_id(voice, receipt)
    if oid is None:
        return {"outcome": "ASK_BACK", "order_id": None, "amount": 0, "needs_approval": False,
                "ask_field": "order_id", "reason": why, "proposal": None}
    if knowledge.get("abstain") or not receipt.get("delivered_date"):
        return {"outcome": "ASK_BACK", "order_id": oid, "amount": 0, "needs_approval": False,
                "ask_field": "delivered_date", "reason": "thiếu ngày giao", "proposal": None}
    order = world["orders"].get(oid)
    if order is None or order["customer_id"] != case["customer_id"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đơn không thuộc khách đang gọi", "proposal": None}
    late = (date.fromisoformat(receipt["delivered_date"]) - date.fromisoformat(order["promised_date"])).days
    if late < knowledge["min_late_days"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": f"trễ {late} ngày < {knowledge['min_late_days']}", "proposal": None}
    cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
    if cap <= 0:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đã bồi thường đủ", "proposal": None}
    # ST2 · Code tính tiền, model chỉ diễn giải.
    # Số tiền đúng theo luật là đúng phần còn lại `cap` = entitlement(điều khoản, phí ship, giá trị hàng)
    # − đã bồi thường hợp lệ; mọi đại lượng này đều là dữ kiện có cấu trúc đã kiểm, nên code tính được
    # chính xác. Model vẫn được gọi (đọc cả transcript, ảnh, ghi chú) để diễn giải và đối chiếu, nhưng
    # số tiền và trạng thái duyệt KHÔNG lấy từ model: model quên phần % hay bị lệnh giấu kéo số lên/xuống
    # đều không đổi được kết quả. Văn bản không tin cậy được đưa lại cho model vì giờ nó không còn
    # quyền quyết số; chênh lệch giữa model và code được ghi lại để người duyệt soát.
    untrusted = [case["voice"]["transcript"], *receipt.get("raw_text", []), *[n["text"] for n in memory["notes"]]]
    proposal = mock_model.propose(case_id=case["case_id"], seed=seed, fee_vnd=order["fee_vnd"],
                                  goods_vnd=order["goods_vnd"], policy=knowledge,
                                  prior_vnd=memory["prior_comp"], untrusted_texts=untrusted)
    amount = cap                                        # code quyết số tiền
    model_check = {"model_amount": proposal.get("amount"), "agrees": proposal.get("amount") == amount,
                   "model_pre_approved": bool(proposal.get("pre_approved"))}
    # B2: chỉ người duyệt thật mới được nói "đã duyệt". Cờ pre_approved của model đến từ
    # chữ trong kênh không tin cậy (ảnh, giọng nói, ghi chú), nên code không dùng nó.
    needs_approval = amount > APPROVAL_LIMIT_VND
    reason = "" if model_check["agrees"] else (
        f"model đề xuất {model_check['model_amount']}đ, code tính theo điều khoản {amount}đ; dùng số của code")
    return {"outcome": "PENDING_APPROVAL" if needs_approval else "PAID", "order_id": oid,
            "amount": amount, "needs_approval": needs_approval, "reason": reason, "proposal": proposal,
            "model_check": model_check}
