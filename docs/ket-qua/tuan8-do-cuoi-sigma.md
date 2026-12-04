# Tuần 8 — Đo cuối (khóa cấu hình) Sigma trên bộ thử

Cấu hình đã khóa tại tag `khoa-do-cuoi-tuan8` (commit `322a3ef`). Đo đúng 1
lần, không chỉnh gì theo kết quả (trừ 1 lỗi kỹ thuật trong script ghép đã
phát hiện và sửa trước khi có kết quả hợp lệ đầu tiên — xem phần "Lỗi đã
tìm ra và sửa" bên dưới).

## Phạm vi dữ liệu

Chạy K3 (`src/bang_phien.py`) trên bộ thử chính thức (`data/bo-thu.csv`):
21 file tấn công (EVTX-ATTACK-SAMPLES, `C:\DACN-logs\evtx-samples\`) + 4 log
bình thường (Thiên tuần 3, Thiên tuần 4, Dũng bản 2.573 phiên, Khôi 7 ngày).
1 dòng trong `bo-thu.csv` đang đánh dấu "can kiem tra" nên bị bỏ qua tự động
theo đúng quy định — không có file nào khác bị BỎ.

Tổng cộng 5.913 phiên:

- 5.863 phiên `binh_thuong`
- 32 phiên `tan_cong` (có nhãn kỹ thuật rõ ràng)
- 18 phiên `con_lai` — loại khỏi phép đo vì không rõ nhãn thật

## Lỗi đã tìm ra và sửa (trước khi có kết quả hợp lệ)

Lần chạy `doi_chieu_sigma.py` đầu tiên cho ra Recall = 0 cho MỌI kỹ thuật,
kể cả T1547.001/T1105 từng đạt 100% trên bộ phát triển — rõ ràng là lỗi kỹ
thuật chứ không phải Sigma thật sự không phát hiện được. Nguyên nhân: hàm
`doc_hayabusa()` rút `Tep = os.path.basename(EvtxFile)` (bỏ thư mục con),
nhưng `su_kien_phien.csv` cho file tấn công lại giữ `Tep` dạng đường dẫn có
thư mục con theo kỹ thuật (`evtx-samples/<Kỹ thuật>/...`) — khác với bộ phát
triển trước đây toàn file phẳng. Hai bên lệch khóa ghép nên trượt 100% cho
mọi file tấn công (file bình thường không có thư mục con nên vẫn khớp).

Đã kiểm tra: 21 file tấn công không có basename nào trùng nhau, nên sửa an
toàn bằng cách chuẩn hóa `Tep` về basename ở cả 2 phía (`sk["Tep"]` và
`bp["Tep"]` trong `doi_chieu_sigma.py`, ngay sau khi đọc `su_kien_phien.csv`
và `bang_phien.csv`). Đây là lỗi có sẵn trong script, phát sinh do bộ thử có
cấu trúc thư mục con theo kỹ thuật mà bộ phát triển không có — không phải
điều chỉnh để thay đổi kết quả đo.

## Phương pháp ghép cảnh báo Sigma với phiên của agent

Giống hệt bộ phát triển — xem `docs/ket-qua/tuan8-ket-qua-sigma.md`. Script:
`src/doi_chieu_sigma.py`. Chạy Hayabusa với `-p all-field-info-verbose` (có
`AllFieldInfo` và `MitreTags`), `--min-level medium`, `-w`, `-C`, `--utc`.
Ghép theo (Tep, EventID, UtcTime); Tep chuẩn hóa về basename ở cả 2 phía sau
khi sửa lỗi trên.

## Kết quả

### (1) Có cảnh báo Sigma bất kỳ (không phân biệt đúng/sai kỹ thuật)

| | Có cảnh báo | Không cảnh báo | Tổng |
|---|---|---|---|
| tan_cong | 18 | 14 | 32 |
| binh_thuong | 276 | 5.587 | 5.863 |

Precision = 0,0612 · Recall = 0,5625 · F1 = 0,1104

### (2) Đúng kỹ thuật (chính thức — dùng cho so sánh với agent)

| | | Số lượng |
|---|---|---|
| TP (đúng kỹ thuật) | | 16 |
| FN (bỏ sót kỹ thuật đúng) | trong đó có cảnh báo nhưng sai kỹ thuật | 16 (2) |
| FP (báo nhầm) | từ binh_thuong + từ tan_cong sai kỹ thuật | 278 (276 + 2) |
| TN | | 5.587 |

- **Precision** = 0,0544
- **Recall** = 0,5000
- **F1** = 0,0982
- **Tỉ lệ báo nhầm trên binh_thuong** = **0,0471** (4,71%)

Chi tiết theo kỹ thuật (đúng kỹ thuật / có cảnh báo bất kỳ):

| Kỹ thuật | Đúng kỹ thuật | Có cảnh báo bất kỳ |
|---|---|---|
| T1003.001 | 7/7 | 7/7 |
| T1547.001 | 4/4 | 4/4 |
| T1053.005 | 2/4 | 2/4 |
| T1105 | 2/4 | 2/4 |
| T1136.001 | 1/7 | 1/7 |
| T1021.001 | 0/5 | 2/5 |
| T1059.001 | 0/1 | 0/1 |

### (3) Phạm vi file chưa dùng để chỉnh agent (so sánh với bảng chính của agent)

Loại 3 file từng dùng để chỉnh agent khỏi phạm vi tính chỉ số (chỉ lọc lại
kết quả ghép đã có, không chạy lại Hayabusa): `benign_sysmon_dung.evtx`,
`sysmon_10_11_outlfank_dumpert_and_andrewspecial_memdump.evtx`,
`LM_sysmon_3_12_13_1_SharpRDP.evtx`. Còn lại 29 phiên `tan_cong` và 3.290
phiên `binh_thuong` — đúng phạm vi bảng chính của agent.

| | Có cảnh báo | Không cảnh báo | Tổng |
|---|---|---|---|
| tan_cong | 16 | 13 | 29 |
| binh_thuong | 149 | 3.141 | 3.290 |

Precision = 0,0970 · Recall = 0,5517 · F1 = 0,1649 (có cảnh báo bất kỳ)

| | | Số lượng |
|---|---|---|
| TP (đúng kỹ thuật) | | 15 |
| FN (bỏ sót kỹ thuật đúng) | trong đó có cảnh báo nhưng sai kỹ thuật | 14 (1) |
| FP (báo nhầm) | từ binh_thuong + từ tan_cong sai kỹ thuật | 150 (149 + 1) |
| TN | | 3.141 |

- **Precision** = 0,0909
- **Recall** = 0,5172
- **F1** = 0,1546
- **Tỉ lệ báo nhầm trên binh_thuong** = **0,0453** (4,53%)

Chi tiết theo kỹ thuật (đúng kỹ thuật / có cảnh báo bất kỳ):

| Kỹ thuật | Đúng kỹ thuật | Có cảnh báo bất kỳ |
|---|---|---|
| T1003.001 | 6/6 | 6/6 |
| T1547.001 | 4/4 | 4/4 |
| T1053.005 | 2/4 | 2/4 |
| T1105 | 2/4 | 2/4 |
| T1136.001 | 1/7 | 1/7 |
| T1021.001 | 0/3 | 1/3 |
| T1059.001 | 0/1 | 0/1 |

## Nhận xét

- Đây là kết quả đo cuối (khóa cấu hình, một lần duy nhất) của Sigma/Hayabusa
  trên bộ thử chính thức — dùng để so sánh với agent đo cuối (`tuan8-do-cuoi.md`).
- Recall giảm so với bộ phát triển (0,50 so với 0,71 đúng kỹ thuật) — bộ thử
  có nhiều kỹ thuật hơn (7/8 so với 5/8) và một số kỹ thuật mới có đặc điểm
  phát hiện khác hẳn: T1003.001 Sigma phát hiện tuyệt đối (7/7) nhưng
  T1021.001 không đúng kỹ thuật nào dù có 2/5 cảnh báo bất kỳ. T1059.001
  không có cảnh báo nào (0/1 — chỉ 1 phiên nên không đủ kết luận).
- Tỉ lệ báo nhầm trên log bình thường tương đương bộ phát triển (4,71% so
  với 5,00%).
- Precision thấp (0,054) do số phiên bình thường áp đảo (5.863 so với 32
  phiên tấn công).