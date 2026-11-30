# Tuần 8 — Kết quả Sigma (Hayabusa) trên bộ phát triển + log bình thường

Cấu hình đã chốt trước khi chạy: xem `docs/ket-qua/tuan8-cau-hinh-sigma.md`.

## Phạm vi dữ liệu

Chạy K3 (`src/bang_phien.py`) trên bộ phát triển + log Dũng + log Thiên tuần 1
(theo `data/bo-phat-trien-so-sanh-v1-v2.csv`). 23 file đưa vào, 10 file bị BỎ
do số phiên gom được lệch với SoPhien trong bộ đo (agent cũng không được chấm
trên các file này, nên không lệch công bằng giữa Sigma và agent). Còn lại
3.119 phiên:

- 3.099 phiên `binh_thuong` (log Dũng 2.573 + log Thiên tuần 1 526)
- 11 phiên `tan_cong` (có nhãn kỹ thuật rõ ràng): T1547.001 (4), T1053.005 (3),
  T1059.001 (2), T1136.001 (2)
- 9 phiên `con_lai` (hoạt động khác trong file tấn công, không khớp đúng
  chuỗi kỹ thuật được gán nhãn) — **loại khỏi phép đo** vì không rõ nhãn thật,
  không thể giả định là bình thường (bài học từ T1: file tồn tại để minh họa
  một kỹ thuật thì các hoạt động khác trong đó thường cũng liên quan tấn công,
  không hẳn là bình thường)

4 kỹ thuật T1105, T1021.001, T1003.001, T1070.001 **không có mặt** trong tập
so sánh này: T1105 bị loại cả 3 file do lệch SoPhien; T1021.001, T1003.001,
T1070.001 không có file nào trong bộ phát triển.

## Phương pháp ghép cảnh báo Sigma với phiên của agent

Script: `src/doi_chieu_sigma.py`.

1. Ghép chính xác: mỗi cảnh báo Hayabusa (RecordID + EventID + thời điểm UTC)
   tra trong `su_kien_phien.csv` (do K3 sinh ra) để biết nó thuộc file nào,
   phiên nào.
2. Với cảnh báo không ghép được bước 1 (ví dụ cảnh báo trên EventID mà agent
   không nạp, như 4688/4624): ghép mờ hồ theo máy (Computer/May) và khoảng
   thời gian của phiên (BatDauUTC–KetThucUTC), đánh dấu `mo_ho = True`.
3. Cảnh báo không rơi vào khoảng thời gian của phiên nào (ví dụ hoạt động nền
   của hệ thống khi không có phiên đăng nhập nào đang mở) thì không tính cho
   bất kỳ phiên nào — không thiên lệch vì agent cũng không thể chấm phiên
   không tồn tại.

Kết quả ghép: 176.853 cảnh báo (medium trở lên) → 32.840 ghép chính xác,
88.086 ghép được với đúng 1 phiên (gồm cả mờ hồ), 88.767 không rơi vào phiên
nào (bỏ qua).

## Kết quả

| | Có cảnh báo Sigma | Không cảnh báo | Tổng |
|---|---|---|---|
| tan_cong (nhãn thật) | TP = 8 | FN = 3 | 11 |
| binh_thuong | FP = 775 | TN = 2.324 | 3.099 |

- **Precision** = 8 / (8+775) = **0,0102**
- **Recall** = 8 / (8+3) = **0,7273**
- **F1** = **0,0202**
- **Tỉ lệ báo nhầm** (FP / (FP+TN)) = 775 / 3.099 = **0,2501** (25,01%)

Chi tiết theo kỹ thuật (trong 11 phiên tan_cong):

| Kỹ thuật | Sigma phát hiện |
|---|---|
| T1547.001 | 4/4 |
| T1059.001 | 2/2 |
| T1136.001 | 2/2 |
| T1053.005 | 0/3 |

Thời gian chạy Hayabusa (tham khảo, chưa so với thời gian chạy agent):
bộ phát triển (27 file, 2,8 MiB) ~6 giây; log bình thường (2 file, 445 MiB)
~1 phút 36 giây.

## Nhận xét

- Sigma/Hayabusa phát hiện khá tốt 3/4 kỹ thuật có dữ liệu so sánh
  (T1547.001, T1059.001, T1136.001: 100%), nhưng bỏ sót hoàn toàn T1053.005
  (0/3) — kỹ thuật này liên quan đến Scheduled Task, có thể bộ luật Sigma
  đang tải không khớp đúng cách Atomic Red Team tạo task trong môi trường
  test.
- Tỉ lệ báo nhầm 25% trên log bình thường là rất cao so với ngưỡng 0,5 của
  agent — ngay cả khi đã chọn mức cảnh báo "medium trở lên" (bỏ qua
  low/informational) để công bằng hơn. Điều này cho thấy dùng Sigma đơn
  thuần để giám sát sẽ tạo ra rất nhiều cảnh báo nhầm cần người phân tích
  xử lý thủ công, trong khi agent có thêm các bước xác minh (dấu vết bắt
  buộc, gọi SLM phân tích ngữ cảnh) để giảm báo nhầm.
- Phạm vi so sánh còn hạn chế: chỉ 4/8 kỹ thuật có đủ dữ liệu để so Sigma
  với agent trên cùng phiên (T1105 bị loại do lệch số phiên, T1021.001/
  T1003.001/T1070.001 không có trong bộ phát triển). Cần bổ sung dữ liệu
  cho các kỹ thuật này nếu muốn so sánh đầy đủ 8 kỹ thuật.