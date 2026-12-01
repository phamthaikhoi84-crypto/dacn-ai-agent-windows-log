# Tuần 8 — Kết quả Sigma (Hayabusa) trên bộ phát triển + log bình thường

Cấu hình đã chốt trước khi chạy: xem `docs/ket-qua/tuan8-cau-hinh-sigma.md`.
Đây là bản sửa sau khi Khôi review (3/12), sửa 3 lỗi đo so với bản đầu.

## Phạm vi dữ liệu

Chạy K3 (`src/bang_phien.py`) trên bộ phát triển + log Dũng + log Thiên tuần 1
(theo `data/bo-phat-trien-so-sanh-v1-v2.csv`). 23 file đưa vào, **10 file vẫn
bị BỎ** do số phiên gom được lệch với SoPhien trong bộ đo. Đã kiểm tra: không
phải do lấy nhầm file trùng tên (đã trỏ đúng 2 thư mục) hay do cache cũ (đã ép
nạp lại từ đầu) — số liệu vẫn y hệt. **Đang chờ Khôi xác nhận** có phải cột
SoPhien được tính từ phiên bản khác (gợi ý từ tên file
`bo-phat-trien-so-sanh-v1-v2.csv`) với file đang có trên máy Thiên hay không.
Kết quả dưới đây dùng tạm 13/23 file còn lại, sẽ chạy lại khi có file đúng.

Còn lại 3.119 phiên:

- 3.099 phiên `binh_thuong` (log Dũng 2.573 + log Thiên tuần 1 526)
- 11 phiên `tan_cong` (có nhãn kỹ thuật rõ ràng): T1547.001 (4), T1053.005 (3),
  T1059.001 (2), T1136.001 (2)
- 9 phiên `con_lai` — **loại khỏi phép đo** vì không rõ nhãn thật

4 kỹ thuật T1105, T1021.001, T1003.001, T1070.001 không có mặt trong tập so
sánh này (T1105 bị loại cả 3 file do lệch SoPhien; 3 kỹ thuật kia không có
trong bộ phát triển).

## Phương pháp ghép cảnh báo Sigma với phiên của agent (đã sửa)

Script: `src/doi_chieu_sigma.py`.

**3 lỗi đã sửa theo review của Khôi:**

1. **Ghép theo giờ sai trường thời gian** — bản đầu dùng cột `Timestamp` mặc
   định của Hayabusa (đó là `TimeCreated`, thời điểm Windows ghi vào log,
   lệch vài mili giây so với giờ thật). Đã sửa: lấy đúng trường `UtcTime`
   (Sysmon tự ghi trong EventData — cùng giá trị với cột `ThoiGianUTC` của
   K3) qua cột `AllFieldInfo` của Hayabusa (chạy với `-p all-field-info-verbose`
   thay vì `-p standard`).

   Khôi đề xuất ghép theo `(Computer, RecordID, EventID)` để bỏ qua giờ hoàn
   toàn, nhưng khi thử thì TP ra 0 tuyệt đối. Kiểm tra trực tiếp phát hiện
   `RecordID` của Hayabusa (đọc đúng `EventRecordID` gốc nhúng trong EVTX) và
   `RecordID` của `su_kien_phien.csv` (do `doc_log.py` tự đánh số lại tuần tự
   1,2,3... khi nạp, không giữ số gốc) là **hai con số khác nhau**, không bao
   giờ khớp được — dù ghép theo máy hay theo tên file. Vì vậy vẫn phải ghép
   theo giờ, chỉ là lấy đúng trường giờ.

2. **TP phải đúng kỹ thuật** — chạy Hayabusa với profile `all-field-info-verbose`
   (có cả `MitreTags`). TP tính khi phiên có cảnh báo mà `MitreTags` chứa
   đúng mã kỹ thuật (`NhanThat`, ví dụ `T1547.001`) — so khớp chính xác theo
   mã kỹ thuật con, không chấp nhận chỉ khớp mã kỹ thuật cha. Phiên tấn công
   có cảnh báo nhưng sai kỹ thuật: tính cả FN (bỏ sót kỹ thuật đúng) và FP
   (báo nhầm kỹ thuật sai), theo quy tắc của agent.

3. **10 file lệch SoPhien** — đã thử trỏ `--thu-muc` chính xác vào 2 thư mục
   (không trỏ rộng `C:\DACN-logs`) và ép nạp lại không dùng cache: kết quả
   không đổi. Không phải lỗi script phía Thiên — đang chờ Khôi kiểm tra tiếp.

**Hạn chế còn lại (chưa phải lỗi, chỉ là xấp xỉ):** 64.522/293.233 tổ hợp
(Tep, EventID, UtcTime) trong `su_kien_phien.csv` bị trùng đúng mili giây
(nhiều sự kiện registry/network xảy ra cùng lúc trong log lớn). Việc ghép chỉ
cần biết "phiên có cảnh báo hay không" (không đếm số lần), nên trùng lặp
không làm sai kết quả, trừ phần hiếm hoi hai sự kiện trùng y hệt giờ nhưng
thuộc hai phiên khác nhau — không kiểm chứng được quy mô ảnh hưởng này trong
phạm vi tuần này.

## Kết quả

### (1) Có cảnh báo Sigma bất kỳ (không phân biệt đúng/sai kỹ thuật)

| | Có cảnh báo | Không cảnh báo | Tổng |
|---|---|---|---|
| tan_cong | 9 | 2 | 11 |
| binh_thuong | 155 | 2.944 | 3.099 |

Precision = 0,0549 · Recall = 0,8182 · F1 = 0,1029

### (2) Đúng kỹ thuật (chính thức — dùng cho so sánh với agent)

| | | Số lượng |
|---|---|---|
| TP (đúng kỹ thuật) | | 8 |
| FN (bỏ sót kỹ thuật đúng) | trong đó có cảnh báo nhưng sai kỹ thuật | 3 (1) |
| FP (báo nhầm) | từ binh_thuong + từ tan_cong sai kỹ thuật | 156 (155 + 1) |
| TN | | 2.944 |

- **Precision** = 0,0488
- **Recall** = 0,7273
- **F1** = 0,0914
- **Tỉ lệ báo nhầm trên binh_thuong** (FP_binh_thuong / (FP_binh_thuong+TN)) = **0,0500** (5,00%)

Chi tiết theo kỹ thuật (đúng kỹ thuật / có cảnh báo bất kỳ):

| Kỹ thuật | Đúng kỹ thuật | Có cảnh báo bất kỳ |
|---|---|---|
| T1547.001 | 4/4 | 4/4 |
| T1136.001 | 2/2 | 2/2 |
| T1059.001 | 1/2 | 2/2 |
| T1053.005 | 1/3 | 1/3 |

## Nhận xét

- Sau khi sửa lỗi ghép giờ, tỉ lệ báo nhầm giảm mạnh từ 25% (bản đầu, ghép mờ
  hồ theo cửa sổ thời gian phiên) xuống còn 5% (ghép chính xác theo UtcTime).
  Bản đầu đã thổi phồng FP rất nhiều vì phần lớn cảnh báo (81%) phải ghép mờ
  hồ, gán bừa cho bất kỳ phiên nào trùng khung giờ.
- Recall giữ ở mức 0,73 (đúng kỹ thuật) / 0,82 (bất kỳ kỹ thuật nào), tương tự
  bản đầu — cho thấy khả năng phát hiện của Sigma không đổi nhiều, chỉ có độ
  chính xác (Precision) là thực sự thấp (0,049) vì số phiên bình thường áp
  đảo (3.099 so với 11 phiên tấn công).
- T1059.001 có 1 phiên bị tính cả FN và FP: Sigma báo cảnh báo nhưng sai kỹ
  thuật (có thể là cảnh báo chung chung không đặc hiệu cho T1059.001).
  T1053.005 vẫn yếu nhất, chỉ đúng 1/3.
- Phạm vi so sánh còn hạn chế: chỉ 4/8 kỹ thuật có đủ dữ liệu, và 10/23 file
  bộ phát triển vẫn chưa dùng được (mục "Phạm vi dữ liệu" ở trên) — kết quả
  này là tạm thời, sẽ cập nhật khi có file đúng từ Khôi.