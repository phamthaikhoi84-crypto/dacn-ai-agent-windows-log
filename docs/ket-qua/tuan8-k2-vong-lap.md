# Tuần 8 — K2: vòng lặp điều tra trên bộ phát triển

Bộ đo: `data/bo-phat-trien-so-sanh-v1-v2.csv` (21 phiên tấn công Atomic Red Team bản đã lọc tiền tố, 5 kỹ thuật;
log bình thường Dũng 2.573 phiên + Thiên tuần 1 526 phiên). Cùng bộ với Sigma (T2). Log bình thường đã dùng để chỉnh
agent nên số báo nhầm trên đó nghiêng có lợi cho agent; so sánh công bằng là lần đo cuối trên bộ thử.

## Lần 1 (2/12/2026 01:49 và 03:27, commit f37ac74, phi4-mini, tối đa 6 lượt)

Lệnh: `python src\danh_gia.py --bo-thu data\bo-phat-trien-so-sanh-v1-v2.csv --thu-muc D:\DoAnChuyenNganh\log-phat-trien --che-do khong-slm dieu-tra --khong-do-som [--nguong 0.3] --ra output\k2-nguong05 (k2-nguong03)`

| Cách | Ngưỡng | Đúng | Sai mã | Báo nhầm Dũng | Báo nhầm Thiên t1 | Tỷ lệ báo nhầm | Precision | Recall | F1 | Phiên hỏi SLM, giây TB, lượt TB |
|---|---|---|---|---|---|---|---|---|---|---|
| Không SLM | 0,5 | 12/21 | 0 | 9 | 1 | 0,32% (10/3.099) | 0,545 | 0,571 | 0,558 | - |
| Vòng lặp điều tra | 0,5 | 9/21 | 0 | 6 | 1 | 0,23% (7/3.099) | 0,562 | 0,429 | 0,486 | 22, 148,9 giây, 3,9 lượt |
| Không SLM | 0,3 | 13/21 | 1 | 12 | 2 | 0,45% (14/3.099) | 0,464 | 0,619 | 0,531 | - |
| Vòng lặp điều tra | 0,3 | 10/21 | 1 | 10 | 1 | 0,35% (11/3.099) | 0,455 | 0,476 | 0,465 | 28, 107,4 giây, 4,0 lượt |

Precision, Recall, F1 tính trên mọi file (gồm log bình thường đã dùng để chỉnh). SLM lỗi: 0 ở cả hai lần.

**Ngưỡng vào vòng lặp: giữ 0,5.** Ngưỡng 0,3 thêm 1 phiên đúng nhưng thêm 1 phiên sai mã và báo nhầm tăng
(vòng lặp 7 → 11, không SLM 10 → 14), không đạt điều kiện đã chốt ngày 29/11 (phát hiện nhiều hơn VÀ báo nhầm không tăng).

**Vòng lặp so với không SLM (ngưỡng 0,5):** chặn được 3 báo nhầm trên log Dũng (phiên #93 T1053.005, #1656 T1547.001,
#1897 T1059.001: 2 phiên SLM kết luận BINH_THUONG, 1 phiên hết lượt) nhưng làm mất 3 phiên tấn công (T1053.005-2,
T1059.001-15, T1547.001-2), cả 3 do SLM kết luận BINH_THUONG. Đọc chi tiết từng lượt thấy 3 nguyên nhân do thiết kế:

1. Khi `ket_luan` bị từ chối vì thiếu số dòng bằng chứng, lời từ chối gợi ý thêm "nếu hợp lệ thì BINH_THUONG".
   Ở T1053.005-2 và T1059.001-15, phi4-mini đã chọn đúng mã, bị từ chối vì thiếu số dòng, rồi đổi sang BINH_THUONG.
2. BINH_THUONG được chấp nhận không kiểm tra. Ở T1547.001-2, kiem_dau_vet báo ĐỦ dấu vết (L3, ghi RunOnceEx) nhưng
   phi4-mini vẫn viết "không có dấu vết bắt buộc" rồi kết luận BINH_THUONG.
3. phi4-mini nhầm mã kỹ thuật với Event ID (`tra_event_id(1053)`, `tra_event_id(462)`), phí lượt.

Sửa (dieu_tra.py, sau lần 1): (1) lời từ chối vì thiếu bằng chứng chỉ chỉ ra dòng dấu vết, không gợi ý BINH_THUONG;
(2) BINH_THUONG khi có ứng viên đủ dấu vết bị hỏi lại đúng 1 lần, kèm các dòng dấu vết, SLM phải nêu hoạt động hợp lệ
cụ thể hoặc kết luận mã; lần thứ hai thì chấp nhận; (3) `id` của tra_event_id chỉ nhận Event ID có trong bảng tra.

## Lần 2 (2/12/2026 13:03, commit 1b52fa2, chỉ chạy vòng lặp, ngưỡng 0,5)

Lệnh: `python src\danh_gia.py --bo-thu data\bo-phat-trien-so-sanh-v1-v2.csv --thu-muc D:\DoAnChuyenNganh\log-phat-trien --che-do dieu-tra --khong-do-som --ra output\k2-lan2`

Kết quả: 11/21 đúng, 0 sai mã, báo nhầm 9/3.099 (Dũng 8, Thiên tuần 1 1), Precision 0,550, Recall 0,524, F1 0,537;
22 phiên hỏi SLM, trung bình 133,5 giây và 5,0 lượt mỗi phiên. SLM lỗi: 0.

Thay đổi theo từng phiên (so với không SLM và lần 1):

| Phiên | Không SLM | Lần 1 | Lần 2 |
|---|---|---|---|
| T1053.005-2, T1059.001-15, T1547.001-2 (tấn công) | đúng | BINH_THUONG | đúng |
| T1547.001-6 (tấn công) | đúng | đúng | BINH_THUONG (hỏi lại vẫn BINH_THUONG, giải thích rỗng) |
| Dũng #1656 (bình thường) | báo nhầm | hết lượt | hết lượt |
| Dũng #93, #1897 (bình thường) | báo nhầm | BINH_THUONG | báo nhầm |
| Dũng #2440 (bình thường) | báo nhầm T1547.001 | báo nhầm T1547.001 | báo nhầm T1059.001 |

Ba chỗ sửa lấy lại đúng 3 phiên tấn công bị mất ở lần 1. Nhưng phi4-mini gốc chưa phân biệt được tấn công với bình
thường: cùng loại phiên, có lần nó trả BINH_THUONG, có lần kết luận tấn công, giải thích không dựa trên dòng log cụ thể.

## So sánh trên cùng bộ (21 phiên tấn công, 3.099 phiên bình thường)

| Cách | Đúng | Sai mã | Báo nhầm | Precision | Recall | F1 | Thời gian phiên có hỏi SLM |
|---|---|---|---|---|---|---|---|
| Sigma (Hayabusa, medium trở lên, đúng kỹ thuật, T2) | 15 | 2 | 5,00% (155) | 0,087 | 0,714 | 0,155 | - |
| Không SLM (luật + dấu vết) | 12 | 0 | 0,32% (10) | 0,545 | 0,571 | 0,558 | - |
| Vòng lặp điều tra lần 1 | 9 | 0 | 0,23% (7) | 0,562 | 0,429 | 0,486 | 148,9 giây |
| Vòng lặp điều tra lần 2 (chốt) | 11 | 0 | 0,29% (9) | 0,550 | 0,524 | 0,537 | 133,5 giây |

Đọc bảng:
- Agent (cả luật lẫn vòng lặp) có precision cao gấp khoảng 6 lần Sigma, đổi lại recall thấp hơn (Sigma bắt 15/21).
- Vòng lặp với phi4-mini gốc ngang luật + dấu vết (F1 0,537 so với 0,558): SLM gốc chưa giúp phát hiện tốt hơn.
  Đây là câu trả lời hiện tại cho câu hỏi cốt lõi của đề tài; fine-tune (D1/D2) là phần còn lại có thể thay đổi kết quả.
- Báo nhầm của agent đo trên log đã dùng để chỉnh nên nghiêng có lợi cho agent; số khách quan là lần đo cuối.

**Chốt cấu hình vòng lặp ở commit 1b52fa2, ngừng chỉnh trên bộ phát triển.** Chỉnh thêm chỉ là chạy theo kết quả
dao động của phi4-mini trên cùng 21 phiên, bộ phát triển sẽ không còn khách quan.
