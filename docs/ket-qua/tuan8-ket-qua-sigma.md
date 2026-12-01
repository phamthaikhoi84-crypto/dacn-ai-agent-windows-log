# Tuần 8 — Kết quả Sigma (Hayabusa) trên bộ phát triển + log bình thường

Cấu hình đã chốt trước khi chạy: xem `docs/ket-qua/tuan8-cau-hinh-sigma.md`.
Bản này là bản cuối sau khi Khôi review (3/12), đã sửa đủ 3 lỗi đo của bản đầu.

## Phạm vi dữ liệu

Chạy K3 (`src/bang_phien.py`) trên bộ phát triển + log Dũng + log Thiên tuần 1
(theo `data/bo-phat-trien-so-sanh-v1-v2.csv`).

**Lỗi đã tìm ra và sửa:** ban đầu Thiên trỏ `--thu-muc` vào
`C:\DACN-logs\bo-phat-trien\evtx`, khiến 10/23 file bị BỎ do số phiên gom
được lệch với cột SoPhien trong bộ đo. Kiểm tra kỹ (không phải do trùng tên
file hay cache cũ) rồi đối chiếu lịch sử lệnh PowerShell: hóa ra trên máy
Thiên có 3 bản bộ phát triển khác nhau (`bo-phat-trien`, `bo-phat-trien-v2`,
`bo-phat-trien-v2-khong-tien-to`), và bản đúng — bản đã lọc tiền tố bằng
`loc-tien-to.ps1`, từng dùng để đo đủ 21 file hôm 22/11 — là
`C:\DACN-logs\bo-phat-trien-v2-khong-tien-to\evtx`. Sau khi trỏ lại đúng thư
mục này, không còn file nào bị BỎ.

Tổng cộng 3.152 phiên:

- 3.099 phiên `binh_thuong` (log Dũng 2.573 + log Thiên tuần 1 526)
- 21 phiên `tan_cong` (có nhãn kỹ thuật rõ ràng): T1547.001 (5), T1053.005 (5),
  T1059.001 (4), T1136.001 (4), T1105 (3)
- 32 phiên `con_lai` — **loại khỏi phép đo** vì không rõ nhãn thật (file tồn
  tại để minh họa một kỹ thuật thì hoạt động khác trong đó thường cũng liên
  quan tấn công, không hẳn là bình thường)

Kỹ thuật T1021.001, T1003.001, T1070.001 không có file nào trong bộ phát
triển, nên vẫn không có mặt trong tập so sánh này.

## Phương pháp ghép cảnh báo Sigma với phiên của agent

Script: `src/doi_chieu_sigma.py`. Chạy Hayabusa với `-p all-field-info-verbose`
(có `AllFieldInfo` và `MitreTags`), `--min-level medium`, `-w`, `-C`.

Ghép theo **(Tep, EventID, UtcTime)**:

- `Tep` lấy từ cột `EvtxFile` của Hayabusa (đường dẫn file nguồn).
- `UtcTime` lấy từ trường `EventData` gốc do Sysmon ghi (nằm trong cột
  `AllFieldInfo`), **không dùng** cột `Timestamp` mặc định của Hayabusa (đó
  là `TimeCreated` — thời điểm Windows ghi vào log, lệch vài mili giây so
  với `UtcTime`). `UtcTime` trong `AllFieldInfo` cùng giá trị với cột
  `ThoiGianUTC` của `su_kien_phien.csv` (K3), nên ghép chính xác tuyệt đối.

Không ghép theo `RecordID` được: Hayabusa đọc trường `EventRecordID` gốc
nhúng trong XML của EVTX, còn `doc_log.py` (bộ nạp log của agent) và
Hayabusa đọc RecordID từ hai trường khác nhau trong EVTX — `doc_log.py`
dùng số thứ tự riêng khi nạp file, không đọc `EventRecordID` gốc — nên hai
giá trị này khác nhau và không dùng làm khóa ghép được, dù ghép theo máy
hay theo tên file.

TP tính theo **đúng kỹ thuật**: phiên có cảnh báo mà `MitreTags` chứa đúng
mã kỹ thuật (`NhanThat`, ví dụ `T1547.001`) — so khớp chính xác mã kỹ thuật
con, không chấp nhận chỉ khớp mã kỹ thuật cha. Phiên tấn công có cảnh báo
nhưng sai kỹ thuật: tính cả FN (bỏ sót kỹ thuật đúng) và FP (báo nhầm kỹ
thuật sai), theo quy tắc của agent.

**Số liệu ghép:** tổng 176.852 cảnh báo (medium trở lên); 0 cảnh báo thiếu
`UtcTime` (toàn bộ đều trên sự kiện Sysmon có EventData); 17 cảnh báo không
ghép được với phiên nào (không có trong `su_kien_phien.csv`). Số dòng sau
khi ghép tăng lên 338.581 do 64.522/293.233 tổ hợp (Tep, EventID, UtcTime)
trong `su_kien_phien.csv` bị trùng đúng mili giây (nhiều sự kiện xảy ra cùng
lúc trong log lớn) — không ảnh hưởng kết quả vì ta chỉ cần biết phiên có
cảnh báo hay không, không đếm số lần.

## Kết quả

### (1) Có cảnh báo Sigma bất kỳ (không phân biệt đúng/sai kỹ thuật)

| | Có cảnh báo | Không cảnh báo | Tổng |
|---|---|---|---|
| tan_cong | 17 | 4 | 21 |
| binh_thuong | 155 | 2.944 | 3.099 |

Precision = 0,0988 · Recall = 0,8095 · F1 = 0,1762

### (2) Đúng kỹ thuật (chính thức — dùng cho so sánh với agent)

| | | Số lượng |
|---|---|---|
| TP (đúng kỹ thuật) | | 15 |
| FN (bỏ sót kỹ thuật đúng) | trong đó có cảnh báo nhưng sai kỹ thuật | 6 (2) |
| FP (báo nhầm) | từ binh_thuong + từ tan_cong sai kỹ thuật | 157 (155 + 2) |
| TN | | 2.944 |

- **Precision** = 0,0872
- **Recall** = 0,7143
- **F1** = 0,1554
- **Tỉ lệ báo nhầm trên binh_thuong** (FP_binh_thuong / (FP_binh_thuong+TN)) = **0,0500** (5,00%)

Chi tiết theo kỹ thuật (đúng kỹ thuật / có cảnh báo bất kỳ):

| Kỹ thuật | Đúng kỹ thuật | Có cảnh báo bất kỳ |
|---|---|---|
| T1547.001 | 5/5 | 5/5 |
| T1105 | 3/3 | 3/3 |
| T1059.001 | 3/4 | 4/4 |
| T1136.001 | 2/4 | 3/4 |
| T1053.005 | 2/5 | 2/5 |

## Nhận xét

- Sau khi dùng đúng bộ phát triển (21/21 file, 5/8 kỹ thuật thay vì 13/23
  file, 4/8 kỹ thuật ở bản trước) và ghép đúng giờ UtcTime, kết quả ổn định:
  Recall 0,71 (đúng kỹ thuật) / 0,81 (bất kỳ), Precision 0,087, tỉ lệ báo
  nhầm trên log bình thường chỉ 5,00%.
- T1053.005 vẫn là kỹ thuật yếu nhất của Sigma (2/5 đúng kỹ thuật), T1547.001
  và T1105 được phát hiện đầy đủ (100%).
- Precision thấp (0,087) chủ yếu do số phiên bình thường áp đảo (3.099 so
  với 21 phiên tấn công) — một tỉ lệ báo nhầm nhỏ (5%) trên tập bình thường
  lớn vẫn tạo ra nhiều FP tuyệt đối hơn số TP.
- Vẫn thiếu T1021.001, T1003.001, T1070.001 trong bộ phát triển — nếu muốn so
- **Lưu ý về tính công bằng:** log Dũng và log Thiên tuần 1 đã được dùng để chỉnh sửa agent trong lúc phát triển (đánh dấu đã dùng để chỉnh trong bộ dữ liệu), nên trên 2 log này agent có lợi thế hơn Sigma khi so sánh tỉ lệ báo nhầm — chưa phải so sánh công bằng giữa 2 phương pháp. So sánh công bằng thực sự sẽ là lần đo cuối trên bộ thử + log máy lạ (chưa từng dùng để chỉnh agent). src/bang_phien.py và src/doi_chieu_sigma.py giữ nguyên để chạy lại cho lần đo cuối đó.
  sánh đầy đủ 8 kỹ thuật cần bổ sung dữ liệu cho 3 kỹ thuật này.