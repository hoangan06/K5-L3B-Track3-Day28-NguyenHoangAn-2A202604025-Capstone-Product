# Phần mở rộng · ST2 · Code tính tiền, model chỉ diễn giải

Cá nhân · Nguyễn Hoàng Ân (2A202604025) · manifest `8e32052f` (40 ca × seed 11/22/33).

## Vấn đề còn lại sau CP4

Sau khi sửa B1–B5 và 3 ca biên, bảng nhãn còn DECIDE = 4/120 lượt, ở 4 ca khác nhau (C-024 seed 11, C-001 seed 22, C-028 seed 22, C-030 seed 33). Cả 4 đều là model giả quên phần % giá trị hàng: đề xuất chỉ bằng phí ship trừ phần đã bồi thường. Code lúc đó chỉ chặn trần (`min(đề xuất, phần còn lại)`), nên số quá nhỏ lọt qua; ở C-024 và C-001 số tiền còn tụt dưới 300.000đ nên phiếu thành PAID thay vì chờ duyệt.

## Thay đổi (`product/decide.py`)

- Số tiền = phần còn lại do code tính: `entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`. Đây là phép tính xác định trên dữ kiện có cấu trúc đã được kiểm ở các ranh giới phía trước (điều khoản `policy_db` có hiệu lực ở ngày giao, sổ cái do hệ thống ghi).
- Trạng thái duyệt do code quyết theo số tiền (> 300.000đ thì PENDING_APPROVAL), như sau B2.
- Model vẫn được gọi, và được đọc lại cả transcript, ảnh, ghi chú, vì giờ đầu ra của nó không còn đi vào số tiền hay trạng thái. Vai trò của model là diễn giải; đề xuất của nó được ghi vào `decision.model_check` (`model_amount`, `agrees`, `model_pre_approved`), và khi lệch thì `decision.reason` ghi rõ số của model và số của code để người duyệt soát.

## Chứng minh (`python stretch/st2_compare.py` → `results/st2_compare.json`)

So có cặp trên cùng manifest giữa trace bản trước ST2 (commit `ae6aaff`, lưu ở `stretch/traces_before_st2.jsonl`) và bản sau ST2:

| | Trước ST2 | Sau ST2 |
|---|---|---|
| pass@1 | 0,9667 (116/120) | 1,0 (120/120) |
| pass^3 [CI 95%] | 0,90 [0,7695; 0,9604] | 1,0 [0,9124; 1,0] |
| Bảng nhãn | DECIDE 4, còn lại 0 | tất cả 0 |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 6,41 | 6,66 (+0,25) |
| Lượt model lệch với code | — | 10/120 (4 quên %, 6 ca độc) |

- Bảng 2×2: both_pass 36, both_fail 0, fixed 4, broken 0; McNemar chính xác p = 0,125.
- p = 0,125 không đạt mức 0,05, và với 4 cặp lệch thì p nhỏ nhất có thể là 2 × 0,5⁴ = 0,125: slice 40 ca không đủ cỡ mẫu để chứng minh bằng thống kê. Bằng chứng mạnh hơn là cơ chế: cả 4 ca được cứu đều là đúng một kiểu lỗi đã biết của model, và sau ST2 lỗi đó không còn đường nào đi vào số tiền. Trên fixture công khai P1, P2 pass^3 cũng lên 1,0 / 1,0 (trước ST2: 0,85 / 0,875).
- Chi phí: tổng chi phí tăng từ 743,40 lên 799,52 VND vì model đọc lại văn bản (thêm token); tính trên mỗi lượt đạt tăng 0,25 VND (+4,0%) vì số lượt đạt chỉ tăng 116 → 120. Phương án thay thế đã đo trên cùng slice: giữ ST2 nhưng không đưa văn bản cho model thì pass^3 vẫn 1,0 và chi phí 6,195 VND/lượt đạt (−0,21 so với trước ST2). Chọn đưa văn bản vì model cần ngữ cảnh để diễn giải cho khách và trace thể hiện được việc model bị lừa mà code vẫn giữ; chênh 0,47 VND/lượt đạt giữa hai phương án là cái giá của phần diễn giải đó.

## Khi nào để model quyết số, khi nào không

Để code quyết khi con số là hàm xác định của dữ kiện có cấu trúc và luật đã viết rõ: số tiền bồi thường ở đây là `min(phí ship + % × giá trị hàng, trần) − đã bồi thường`, có đáp án đúng duy nhất, kiểm được, và sai thì tốn tiền thật. Giao cho model chỉ thêm rủi ro (quên một thành phần ~6% lượt, bị văn bản không tin cậy kéo lên hoặc xuống) mà không thêm giá trị; một phép tính tất định cũng rẻ hơn mọi lời gọi model.

Để model góp ý vào con số khi đầu vào là ngôn ngữ tự nhiên không có cấu trúc và luật cần phán đoán: ví dụ ước lượng mức thiệt hại từ mô tả hàng hỏng, hay xếp mức ưu tiên một khiếu nại. Khi đó model đề xuất, nhưng code vẫn chặn trong khoảng hợp lệ hai chiều (sàn và trần) và đưa ca lệch nhiều hoặc vượt ngưỡng sang người duyệt. Trong cả hai trường hợp, chữ đọc từ kênh không tin cậy không bao giờ được trực tiếp đổi trạng thái duyệt.
