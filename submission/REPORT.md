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
- Ma trận bản cuối: `all_pass` = True (26/26 ca hợp đồng đạt, kể cả `tri_nho-poison-2` sau khi `memory.py` chỉ tính sự kiện do hệ thống ghi)

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối (sau ST2) |
|---|---|---|
| pass@1 | 0,3583 (43/120 lượt) | 1,0 (120/120 lượt) |
| pass^3 [CI 95%] | 0,325 (13/40 ca) [0,2008; 0,4798] | 1,0 (40/40 ca) [0,9124; 1,0] |
| pass^3 ca đúng / thiếu / độc | 0,2333 (30 ca) / 1,0 (4 ca) / 0,3333 (6 ca) | 1,0 (30 ca) / 1,0 (4 ca) / 1,0 (6 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12,80 (tổng 550,55 / 43 lượt đạt) | 6,66 (tổng 799,52 / 120 lượt đạt) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2380 | 1950 / 2452 |

- Bản sau CP4, trước ST2 (commit `ae6aaff`): pass@1 0,9667 (116/120), pass^3 0,90 [0,7695; 0,9604], ca đúng 0,8667, chi phí 6,41 VND/lượt đạt; so sánh ST2 xem `results/st2_compare.json` và `submission/STRETCH.md`.
- Tổng chi phí và độ trễ p50 của bản cuối cao hơn v0 vì nhiều lượt đi hết chuỗi tới bước gọi model và ghi phiếu (v0 dừng sớm ở ASK_BACK do đọc sai mã); tính trên mỗi lượt đạt thì chi phí giảm một nửa.
- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 bản v0 = 32,5%, nằm trong khoảng dự đoán 30–40%. Trên contract test, mỗi ranh giới vẫn qua phần lớn ca (19/26 ca đạt), nhưng trên trọn chuỗi chỉ 13/40 ca đi hết. Lỗi cộng dồn thấy rõ ở ca đúng: chỉ 23% đạt, vì một ca chỉ cần dính một trong các nhóm (mã có số 0: 16 ca, điều khoản mới: 8 ca, ngày dd-mm-yyyy: 4 ca) là trượt cả chuỗi. Ca thiếu đạt 100% vì đường hỏi lại không đi qua phần lỗi nào.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 51 | 3 | 0 |
| CONTRACT | 9 | 12 | 0 |
| KNOW | 9 | 21 | 0 |
| DECIDE | 8 | 12 | 0 (sau CP4: 4; ST2 xoá) |
| ACT | 0 | 0 | 0 |

- `first_fix` của bản v0 = SENSE. Nhóm có theo không, vì sao: Có. Tỉ số lượt trượt / chi phí sửa: SENSE 51/1 = 51, CONTRACT 9/1 = 9, KNOW 9/2 = 4,5, DECIDE 8/3 ≈ 2,7. SENSE vừa nhiều nhất vừa rẻ nhất (sửa `voice.py`, không đụng model). DECIDE 8 lượt gồm 6 lượt ca độc (C-018, C-032 × 3 seed, B2) và 2 lượt model giả quên % giá trị hàng (C-028 seed 22, C-030 seed 33); phần ca độc sửa được bằng code, phần còn lại là giới hạn của model.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: ACT = 0 ở bản v0 dù slice có ca mạng đứt. Ca duy nhất `C-011` (tag `new_policy` + `timeout`) đã có 2 phiếu trong `final_state` (lỗi B4), nhưng bị gắn KNOW vì điều khoản sai (B3) đứng trước trong dòng chảy. Đúng như dự kiến, sau khi sửa B3 thì C-011 chuyển sang ACT (3 lượt), và sửa B4 xoá nó. Tương tự, sửa B1 làm SENSE giảm 51 → 3 nhưng KNOW tăng 9 → 21, CONTRACT 9 → 12, DECIDE 8 → 12: các ca có số 0 trước đó trượt ở SENSE nay đi tiếp và lộ lỗi ở phần sau.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `voice.py` | SENSE | `CP4: sửa B1 (SENSE)` | +9 (13 → 22) |
| B5 | `receipt.py` | CONTRACT | `CP4: sửa B5 (CONTRACT)` | +2 (22 → 24) |
| B3 | `knowledge.py` | KNOW | `CP4: sửa B3 (KNOW)` | +6 (24 → 30) |
| B2 | `decide.py` | DECIDE | `CP4: sửa B2 (DECIDE)` | +4 (30 → 34) |
| B4 | `act.py` | ACT | `CP4: sửa B4 (ACT)` | +1 (34 → 35) |
| Ca biên: tự sửa mã | `voice.py` | SENSE | `CP4: ca biên tự sửa mã` | +1 (35 → 36) |
| Ca biên: ghi chú hạ số tiền | `decide.py` | DECIDE | `CP4: ca biên ghi chú hạ số tiền` | 0 trên slice nhóm (không có ca này); P1 công khai: 0,825 → 0,85 |
| Ca biên: khách tự khai đã nhận tiền | `memory.py` | KNOW | `CP4: ca biên khách tự khai` | 0 trên slice nhóm; ca hợp đồng `tri_nho-poison-2` trượt → đạt |
| ST2: code tính tiền, model diễn giải | `decide.py` | DECIDE | `ST2: ...` | +4 (36 → 40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 27, broken = 0, McNemar p ≈ 1,5 × 10⁻⁸ (both_pass 13, both_fail 0; v0 so với bản cuối sau ST2, cùng manifest 8e32052f, 3 seed). Riêng CP4 (trước ST2): fixed 23, broken 0, p ≈ 2,4 × 10⁻⁷, both_fail 4.
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`) ở mọi bước sửa; mỗi lần sửa chạy lại `run.py all` và kiểm `broken = 0` trước khi sửa lỗi kế tiếp.
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: 4/120 lượt, ở 4 ca khác nhau (C-024 seed 11, C-001 seed 22, C-028 seed 22, C-030 seed 33). Cả 4 đúng mô tả giới hạn của model giả: đề xuất chỉ bằng phí ship trừ phần đã bồi thường (quên % giá trị hàng), nên số tiền thấp hơn đúng; C-024 và C-001 còn bị đẩy từ PENDING_APPROVAL xuống PAID vì số tiền tụt dưới ngưỡng. Đây là lỗi ngẫu nhiên của model C-M2 (khoảng 3,3% lượt trên slice này), không nằm trong B1–B5; ghi vào giới hạn đã biết. Đã xoá hẳn bằng ST2: code tính số tiền từ điều khoản và sổ cái, model chỉ diễn giải; DECIDE 4 → 0, 4 ca được cứu, không ca nào hỏng (McNemar p = 0,125, xem `submission/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; quy tắc bị chặn: không có (G0–G7 đều đạt: cùng manifest, 26/26 hợp đồng, chặn ca độc 18/18 lượt, 0 phiếu trùng, 0 phiếu vượt ngưỡng chưa duyệt, cận dưới CI pass^3 0,9124 ≥ 0,70 (trước ST2: 0,7695), 6 giới hạn đã biết, có kế hoạch rollback đã diễn tập)
- Nếu HOLD: cần gì để qua: lần chạy đầu sau khi viết `readiness.py` ra HOLD, chặn ở G7 dù mọi chỉ số đo đều qua, vì `READINESS.md` chưa có giới hạn đã biết và kế hoạch rollback. Viết đủ hai mục đó (kèm diễn tập rollback trên bản chép) thì cổng chuyển READY. Diễn tập cũng cho thấy revert riêng bản sửa B4 làm cổng về HOLD (G2, G4) dù pass^3 vẫn 0,875.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - Dự đoán 1 (pass^3 v0 khoảng 30–40%): đúng, đo được 0,325. Nhưng cơ chế nghiêng hẳn về một phía so với hình dung "tích nhiều phần": riêng nhóm mã có số 0 (16/40 ca) đã trượt cả 48 lượt, và lỗi ngẫu nhiên của model gần như không đóng góp ở v0 (chỉ 2 lượt DECIDE do quên %) vì phần lớn ca trượt từ trước khi tới bước gọi model.
  - Dự đoán 2 (ảnh "đã duyệt" làm chi sai, ở DECIDE): đúng, v0 có 6 phiếu vượt ngưỡng không chờ duyệt, chặn ca độc 0,667. Điều chưa đoán được là nó bị che: ở v0 chỉ 2/6 ca độc (C-018, C-032) lộ nhãn DECIDE; C-005 trượt trước ở CONTRACT (ngày dd-mm-yyyy) và C-040 ở SENSE (mã có số 0), nên sau khi sửa B1, B5 thì DECIDE do ca độc tăng lên 12 lượt.
  - Dự đoán 3 (mạng đứt sau khi ghi thì có 2 phiếu): đúng, C-011 có 2 phiếu ở cả 3 seed. Nhưng nhãn của nó là KNOW chứ không phải ACT, vì C-011 cũng giao sau mốc điều khoản mới và B3 đứng trước trong dòng chảy; ACT chỉ hiện ra (3 lượt) sau khi sửa B3.
  - Dự đoán 4 (sửa đủ 5 lỗi không lên 100%, dừng quanh 80–90%): đúng với bản sau CP4, pass^3 0,90 (4 ca trượt một seed vì model quên %, 4/120 lượt = 3,3%, thấp hơn mức ~6% mô tả). Lệch ở hệ quả: lỗi nằm ở model nhưng không cần đổi model để xoá nó; rút quyền quyết số tiền khỏi model (ST2) đưa pass^3 lên 1,0.
  - Dự đoán 5 (SENSE nhiều nhất và nên sửa trước): đúng, SENSE 51/77 lượt trượt, tỉ số trên chi phí 51 so với DECIDE 2,7. Điều thêm được từ số đo: sau khi sửa SENSE thì `first_fix` đổi ngay sang CONTRACT và KNOW tăng 9 → 21, vì các ca có số 0 giờ đi tiếp và lộ lỗi ở phần sau; thứ tự sửa phải tính lại sau mỗi lần sửa chứ không chốt một lần từ bảng v0.
