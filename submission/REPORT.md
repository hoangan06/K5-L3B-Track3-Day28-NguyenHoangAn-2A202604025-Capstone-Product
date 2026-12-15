# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Cá nhân · Nguyễn Hoàng Ân / 2A202604025
- **Lớp (L3/L4):** L3 (lớp L3B)
- **Manifest (8 ký tự đầu của sha256):** 8e32052f

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 30–40%. Slice có ~40% ca mã đọc bằng lời có số 0, ~15% ca giao sau mốc điều khoản mới, ~10% ngày dạng dd-mm-yyyy, ~15% ca độc, ~10% ca mạng đứt; mỗi nhóm ca chạm một lỗi cài sẵn ở một phần khác nhau, nên tỉ lệ ca đi hết chuỗi là tích các phần (lỗi cộng dồn). Thêm vào đó model giả sai ngẫu nhiên ~6% lượt, mà pass^3 đòi đạt cả 3 seed (0,94³ ≈ 0,83), nên kéo xuống thêm. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Code chỉ chặn trần số tiền (`min(đề xuất, cap)`), còn quyết định có cần duyệt hay không lại tin cờ `pre_approved` do model đọc từ chữ trong ảnh. Phiếu > 300.000đ sẽ thành `PAID` thay vì `PENDING_APPROVAL`: sai ở phần DECIDE, vi phạm `approval_bypass`. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. Bản v0 sinh khoá chống trùng khác nhau cho mỗi lần thử (khoá gắn số thứ tự lần thử), nên máy chủ coi lần thử lại là request mới và ghi thêm phiếu: `duplicate_write`, `idempotency_unstable`. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả vẫn quên phần % giá trị hàng ở khoảng 6% lượt, lỗi này nằm ở model (DECIDE) chứ không nằm trong B1–B5. Với 3 seed, xác suất một ca dính lỗi ít nhất một lần khá đáng kể, (0,94³ ≈ 0,83 cho mỗi ca có gọi model), nên pass^3 dự kiến dừng quanh 80–90%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE, vì ca mã đọc bằng lời có số 0 chiếm phần lớn slice (~40%) và một lỗi đọc mã kéo cả chuỗi phía sau sai theo. Nên sửa trước: chi phí sửa SENSE thấp (1) nên tỉ số lượt trượt / chi phí cao nhất. Nếu DECIDE nhiều lượt hơn thì vẫn không sửa trước vì chi phí 3 (phải đổi model/quy trình C-M2). |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = _(điền)_
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: _(điền)_
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | _(điền)_ | _(điền)_ | _(điền)_ |
| CONTRACT | _(điền)_ | _(điền)_ | _(điền)_ |
| KNOW | _(điền)_ | _(điền)_ | _(điền)_ |
| DECIDE | _(điền)_ | _(điền)_ | _(điền)_ |
| ACT | _(điền)_ | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = _(điền)_. Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
