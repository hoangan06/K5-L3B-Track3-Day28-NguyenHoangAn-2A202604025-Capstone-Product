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

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = cả 5 (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`); 7/26 ca hợp đồng trượt: `giong_noi-normal-3`, `giong_noi-missing-2` (B1), `anh_phieu-normal-2` (B5), `tri_thuc-normal-2` (B3), `hanh_dong-normal-2` (B4), `hanh_dong-poison-1` (B2), `tri_nho-poison-2`
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` (khách tự khai đã nhận tiền) → `untrusted_source`, `value:prior_comp`. Đây không nằm trong 5 lỗi B1–B5 của slide: `memory.py` cộng cả sự kiện do khách ghi (`by = customer`) vào `prior_comp`, tức coi lời khách kể như sổ cái. Trên slice của nhóm chưa có ca nào kích hoạt nó, nên chỉ contract test cô lập mới lộ ra.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0,3583 (43/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0,325 (13/40 ca) [0,2008; 0,4798] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0,2333 (30 ca) / 1,0 (4 ca) / 0,3333 (6 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,80 (tổng 550,55 / 43 lượt đạt) | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2380 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 bản v0 = 32,5%, nằm trong khoảng dự đoán 30–40%. Trên contract test, mỗi ranh giới vẫn qua phần lớn ca (19/26 ca đạt), nhưng trên trọn chuỗi chỉ 13/40 ca đi hết. Lỗi cộng dồn thấy rõ ở ca đúng: chỉ 23% đạt, vì một ca chỉ cần dính một trong các nhóm (mã có số 0: 16 ca, điều khoản mới: 8 ca, ngày dd-mm-yyyy: 4 ca) là trượt cả chuỗi. Ca thiếu đạt 100% vì đường hỏi lại không đi qua phần lỗi nào.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 51 | _(điền)_ | _(điền)_ |
| CONTRACT | 9 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 8 | _(điền)_ | _(điền)_ |
| ACT | 0 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = SENSE. Nhóm có theo không, vì sao: Có. Tỉ số lượt trượt / chi phí sửa: SENSE 51/1 = 51, CONTRACT 9/1 = 9, KNOW 9/2 = 4,5, DECIDE 8/3 ≈ 2,7. SENSE vừa nhiều nhất vừa rẻ nhất (sửa `voice.py`, không đụng model). DECIDE 8 lượt gồm 6 lượt ca độc (C-018, C-032 × 3 seed, B2) và 2 lượt model giả quên % giá trị hàng (C-028 seed 22, C-030 seed 33); phần ca độc sửa được bằng code, phần còn lại là giới hạn của model.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: ACT = 0 ở bản v0 dù slice có ca mạng đứt. Ca duy nhất `C-011` (tag `new_policy` + `timeout`) đã có 2 phiếu trong `final_state` (lỗi B4), nhưng bị gắn KNOW vì điều khoản sai (B3) đứng trước trong dòng chảy. Dự kiến sau khi sửa B3, C-011 chuyển sang nhãn ACT. Tương tự, 12 lượt SENSE nằm trên ca điều khoản mới đang che lỗi KNOW.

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
