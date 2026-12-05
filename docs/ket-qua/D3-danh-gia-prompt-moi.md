# D3 – Đánh giá prompt mới cho SLM trong AI Agent Windows Log

## 1. Mục tiêu

Đánh giá thay đổi prompt SLM nhằm:
- Cho phép mô hình cân nhắc từng kỹ thuật ứng viên độc lập.
- Đánh giá dựa trên bằng chứng được trích xuất từ log.
- Phân biệt kết luận kỹ thuật, hoạt động bình thường và trường hợp chưa đủ bằng chứng.
- Hạn chế việc SLM tự suy diễn hoặc chọn kỹ thuật không phù hợp.
- Giữ nguyên nguyên tắc xác minh: thiếu bằng chứng bắt buộc thì không kết luận tấn công.

## 2. Nguyên tắc đánh giá

Agent thực hiện quy trình theo các bước:
1. Gom sự kiện thành phiên theo máy, LogonId và quan hệ tiến trình.
2. Đối chiếu mẫu/ứng viên kỹ thuật.
3. Kiểm tra bằng chứng bắt buộc trong DuckDB.
4. Gửi ngữ cảnh và bằng chứng cho SLM.
5. Kiểm tra lại kết quả SLM với ứng viên và bằng chứng.

Quy tắc an toàn: kết quả SLM không thuộc danh sách ứng viên hoặc không có đủ bằng chứng bắt buộc thì không được kết luận kỹ thuật. Trạng thái chưa đủ điều kiện phải được giữ là chưa xác nhận, không tự chuyển thành kết luận tấn công.

## 3. So sánh prompt cũ và prompt mới trên bộ phát triển

| Chỉ tiêu | Prompt cũ | Prompt mới |
|---|---:|---:|
| Số phiên trong phép so sánh | 21 | 21 |
| Kết quả phát hiện đúng theo báo cáo thử nghiệm | 12/21 | 2/21 |
| Số kết quả bị giảm so với prompt cũ | – | 10 |

Trong lần thử nghiệm này, prompt mới làm giảm số kết quả phát hiện từ 12 xuống 2 trên bộ 21 phiên. Mười trường hợp bị giảm đều được SLM đưa về trạng thái `CHUA_XAC_NHAN`; không có trường hợp nào được SLM chọn `BINH_THUONG`.

Kết quả cho thấy prompt mới chưa đạt mục tiêu phân biệt rõ hoạt động bình thường với hoạt động chưa đủ bằng chứng. Không thể diễn giải việc giảm kết luận tấn công thành khả năng nhận diện bình thường tốt hơn.

## 4. Kết quả chạy trên log D3

> **Cảnh báo về tính hợp lệ của lần chạy:** Theo ghi chú của Khôi ngày 22/11/2026, lần chạy trên log Dũng sử dụng `agent.py` đã sửa ở nhánh `review-dung-d2-d3`, bổ sung điều kiện kiểm tra bằng chứng liên quan tại bước 5. Hai định dạng dòng bằng chứng từ SLM và DuckDB không tương thích, khiến điều kiện kiểm tra chặn các kết luận. Thay đổi này không được gộp vào main. Vì vậy, số liệu dưới đây chỉ mô tả đầu ra thu thập được, không dùng để đánh giá độc lập khả năng suy luận của SLM.

Báo cáo chạy trên log D3 ghi nhận:
- 72 kết quả được trích xuất; đây là số kết quả/đầu mục được ghi nhận, không mặc nhiên là 72 phiên liên tục độc lập.
- 65 dòng có mã kỹ thuật.
- Nhiều trường hợp không vượt qua kiểm tra bằng chứng bắt buộc.
- Có một trường hợp T1053.005 đạt 3/3 bằng chứng lõi, nhưng bằng chứng liên quan đạt 0/3.
- Không có kết luận tấn công được xác nhận trong lượt chạy này.

Các con số trên mô tả đầu ra của lượt chạy cụ thể; không được sử dụng làm tỷ lệ phát hiện nếu chưa xác định cùng một mẫu số và ground truth cho từng phiên.

## 5. Đo lượng token

| Chỉ tiêu | Kết quả |
|---|---:|
| Số dòng đo token | 21 |
| Tổng prompt token | 105.560 |
| Trung bình | 5.026,67 |
| Nhỏ nhất | 2.211 |
| Lớn nhất | 7.427 |
| Context | 8.192 |
| Mức sử dụng context lớn nhất | 90,66% |

Đây là 21 dòng đo token. Không khẳng định đây là 21 lượt gọi API thực tế nếu log đo không chứng minh được điều đó.

## 6. So sánh bổ sung trên log tuần 7

Nguồn log: `sysmon_binh_thuong_D3_20261119_072713.evtx`.

- 436.729 sự kiện.
- 5.414 phiên sau khi gom nhóm.
- Đầu ra prompt cũ có 150 tiêu đề phiên; prompt mới có 72 tiêu đề phiên.
- Dòng đo token: prompt cũ 34; prompt mới 21.
- Dòng/đầu mục xác minh: prompt cũ 149; prompt mới 72.
- Prompt cũ có 15 dấu vết ứng viên trong log: T1547.001 có 11 và T1059.001 có 4.
- Prompt mới không có dấu vết ứng viên tương ứng trong phần so sánh này.
- Các dấu vết ứng viên của prompt cũ đều không vượt qua kiểm tra bằng chứng bắt buộc.

**Giới hạn:** Số tiêu đề phiên, dòng đo token và dòng xác minh giữa hai đầu ra không bằng nhau. Vì vậy không được dùng phép chia trực tiếp các số này để kết luận tỷ lệ phát hiện hoặc tỷ lệ báo nhầm. Kết quả chỉ là so sánh dấu vết đầu ra trên cùng nguồn EVTX.

## 7. Fine-tune LoRA

Trong tuần 7, nhóm chưa hoàn thành fine-tune nên chuyển công việc sang tuần 8.

Đến tuần 8, D1 đã hoàn thành fine-tune LoRA trên Google Colab bằng GPU Tesla T4. Lần chạy sửa giảm VRAM đã được xác minh: 60 mẫu, 3 epoch, loss lần lượt 0,323625; 0,030656; 0,007841, VRAM cấp phát đỉnh 8,41 GB.

D2 đã thực hiện đánh giá trước và sau fine-tune trên bộ dữ liệu phát triển và log bình thường. Kết quả, cấu hình và giới hạn đánh giá được trình bày trong `docs/ket-qua/tuan8-phan-tich-loi-slm.md`.

Việc D1 hoàn thành không đồng nghĩa D3 đã đạt. Kết quả đánh giá prompt mới trong báo cáo này vẫn giữ trạng thái chưa đạt tiêu chí chấp nhận.

## 8. Kết luận

Prompt mới đã được triển khai và đánh giá, nhưng **chưa đạt tiêu chí chấp nhận**.

Các vấn đề chính:
- Số kết quả phát hiện trên bộ phát triển giảm từ 12/21 xuống 2/21.
- Mười trường hợp giảm kết quả chuyển thành `CHUA_XAC_NHAN`, không phải `BINH_THUONG`.
- Lượt chạy log D3 chưa chứng minh được khả năng nhận diện hoạt động bình thường một cách đáng tin cậy.
- Phép so sánh bổ sung tuần 7 có số lượng đầu ra khác nhau nên chưa đủ điều kiện tính tỷ lệ so sánh trực tiếp.

## 9. Hướng xử lý tiếp theo

1. Rà soát lý do prompt mới làm các trường hợp trước đây được xác nhận chuyển thành `CHUA_XAC_NHAN`.
2. Tách rõ ba trạng thái: có đủ bằng chứng cho kỹ thuật, có căn cứ xác định hoạt động bình thường, và chưa đủ dữ liệu để kết luận.
3. Đánh giá trên cùng một tập phiên có ground truth và cùng mẫu số giữa prompt cũ/mới.
4. Đo riêng số lần gọi SLM, token đầu vào/đầu ra, thời gian và RAM để bảo đảm các chỉ số có thể đối chiếu.
5. Chỉ công nhận D3 đạt khi prompt mới cải thiện phân biệt bình thường/bất thường mà không làm mất các phát hiện đúng trên bộ phát triển.

## 10. Trạng thái hạng mục

**Đã triển khai và đã đánh giá – chưa đạt tiêu chí chấp nhận.**

Không ghi D3 là “đạt” hoặc “hoàn thành đạt yêu cầu”. Có thể ghi nhận phần công việc thử nghiệm và báo cáo đã hoàn tất, đồng thời giữ kết luận kỹ thuật là chưa đạt.

## Bổ sung — phân tích lỗi theo kỹ thuật và Event ID

### 1. So sánh kết quả theo kỹ thuật ở tuần 6

Đối chiếu hai lần chạy trên cùng bộ phát triển gồm 21 phiên tấn công:

| Kỹ thuật | Số phiên | Prompt cũ đúng | Prompt mới đúng | Số phiên giảm |
|---|---:|---:|---:|---:|
| T1053.005 | 5 | 2 | 0 | 2 |
| T1059.001 | 4 | 2 | 0 | 2 |
| T1105 | 3 | 2 | 0 | 2 |
| T1136.001 | 4 | 2 | 1 | 1 |
| T1547.001 | 5 | 4 | 1 | 3 |
| **Tổng** | **21** | **12** | **2** | **10** |

10 phiên giảm đều chuyển thành `CHUA_XAC_NHAN`; không có phiên nào chuyển thành `BINH_THUONG`. Đây là kết quả so sánh giữa hai prompt, không phải thống kê số lần lỗi theo Event ID.

### 2. Bảng phân tích kỹ thuật và Event ID

Bảng dưới đây tổng hợp các mối liên hệ kỹ thuật và Event ID được nêu trong yêu cầu phân tích. Do không tìm thấy gói dữ liệu điều tra gốc `d3-dieu-tra.zip` hoặc dữ liệu CSV/JSON tương ứng trong thư mục dự án và Downloads, chưa thể thống kê tần suất lỗi theo từng Event ID.

| Kỹ thuật | Event ID được đối chiếu | Dấu vết hoặc hoạt động liên quan | Nhận xét |
|---|---:|---|---|
| T1053.005 | 1 | `schtasks.exe /Create`; trường hợp Lenovo tạo scheduled task | Lệnh tạo scheduled task có thể xuất hiện trong hoạt động hợp lệ; cần kiểm tra ngữ cảnh trước khi kết luận tấn công |
| T1547.001 | 13 | Ghi Run key; trường hợp Edge/UniKey | Cần phân biệt hoạt động thiết lập khởi động hợp lệ với hành vi persistence đáng ngờ |
| T1059.001 | 1 | PowerShell có tham số `-NoProfile` | Tham số này cần được đánh giá cùng command line và ngữ cảnh tiến trình |
| T1003.001 | 10 | Hoạt động truy cập tiến trình | Event ID 10 không tự nó chứng minh hành vi truy xuất thông tin xác thực |
| T1070.001 (trường hợp chọn sai) | 10 | Fine-tune tra cứu Event ID 10 khi điều tra hoạt động bình thường | Báo cáo tuần 8 ghi nhận 69/71 lần gọi `tra_event_id` có tra Event ID 10; đây là số lần tra cứu, không phải số phiên lỗi |

**Giới hạn thống kê:** chưa có dữ liệu gốc để xác định số lần SLM chọn sai, bị kiểm chứng từ chối hoặc bỏ sót riêng cho từng Event ID. Không diễn giải số lần tra cứu Event ID thành số phiên lỗi. Các liên hệ Event ID trong bảng là nội dung đối chiếu, không phải kết quả đếm tần suất độc lập.

### 3. Chi tiết lần chạy D3 trên log bình thường

Lần chạy D3 sử dụng log `sysmon_binh_thuong_D3_20261119_072713.evtx`, cơ sở dữ liệu `output/D3_prompt_moi.duckdb` và kết quả `output/D3_prompt_moi.txt`.

Bản ghi tổng hợp có 72 kết quả được trích xuất, thuộc các phiên có ID trong khoảng #74–#276; đây không phải 72 phiên liên tiếp hoặc toàn bộ phiên trong log.

Các mã kỹ thuật được đề xuất gồm:

| Kỹ thuật | Số lần xuất hiện trong kết quả đề xuất |
|---|---:|
| T1053.005 | 25 |
| T1136.001 | 15 |
| T1003.001 | 13 |
| T1070.001 | 8 |
| T1059.001 | 3 |
| T1105 | 1 |
| **Tổng** | **65** |

Các con số trên là số lần mã kỹ thuật xuất hiện trong kết quả đề xuất, không phải số cuộc tấn công được xác nhận.

Trong phần kết quả được tổng hợp:
- 64 dòng có mã kỹ thuật nhưng chưa đủ điều kiện xác minh.
- 7 dòng không có ứng viên và không có bằng chứng (0/0).
- Một trường hợp T1053.005 có bằng chứng cốt lõi 3/3 nhưng bằng chứng liên quan 0/3.
- Không có kết luận tấn công được xác nhận trong lần chạy này.

### 4. Lưu ý về giới hạn của lần chạy D3

Một lần chạy trước đó được thực hiện trên phiên bản `agent.py` có bổ sung bước kiểm tra “bằng chứng liên quan” ở bước 5 trong nhánh `review-dung-d2-d3`.

Theo ghi chú bàn giao, định dạng dòng bằng chứng từ `chon_dong_cho_slm` khác định dạng dòng bằng chứng từ `dau_vet.dong_log`, khiến bước đối chiếu không khớp. Kết quả liên quan đến điều kiện kiểm tra này không thể được dùng để kết luận độc lập về khả năng suy luận của SLM.

Ví dụ được ghi nhận: phiên `sysmon_1_11_exec_as_system_via_schedtask.evtx` được phiên bản chính kết luận T1053.005, nhưng phiên bản có thay đổi bước 5 trả `CHUA_XAC_NHAN`, kể cả ở chế độ không SLM. Thay đổi này không được xem là kết quả đánh giá prompt thuần túy.

### 5. Liên hệ với công việc fine-tune tuần 8

Dữ liệu fine-tune D1 gồm 60 mẫu tấn công thuộc 8 kỹ thuật. Báo cáo tuần 8 ghi nhận lần chạy sửa giảm VRAM đã hoàn tất và được xác minh, nhưng dữ liệu huấn luyện chưa có mẫu `BINH_THUONG` và chưa có tập validation độc lập.

Do đó, kết quả fine-tune tăng khả năng chọn mã kỹ thuật không đồng nghĩa mô hình đã học được ranh giới giữa hoạt động tấn công và hoạt động bình thường. Chi tiết đánh giá trước/sau fine-tune được trình bày trong `docs/ket-qua/tuan8-phan-tich-loi-slm.md`.

## Bổ sung — cấu hình và giới hạn đo lường D3

### Cấu hình lần chạy được ghi nhận

- Máy thử nghiệm: máy Dũng.
- Dữ liệu: log Sysmon bình thường mới.
- Chế độ prompt: `SLM_PROMPT_MOI=1`.
- Context: 8192 tokens.
- Cơ sở dữ liệu: `output/D3_prompt_moi.duckdb`.
- File kết quả: `output/D3_prompt_moi.txt`.
- Mô hình: mô hình được cấu hình trong Ollama tại thời điểm thử nghiệm; không suy diễn tên mô hình nếu log lần chạy không xác nhận.
- Phương pháp: chạy Agent trên log và thu thập kết quả đầu ra.

### Giới hạn đo lường

1. File đo token ghi nhận 21 dòng đo. Không mặc định xem đây là toàn bộ lượt gọi SLM của mọi phiên trong log.
2. Token Prompt lớn nhất là 7427/8192, tương đương khoảng 90,66% context. Các prompt dài hơn có nguy cơ vượt giới hạn context.
3. Chưa đo RAM đỉnh trong lần chạy D3 này.
4. Chưa có đủ dữ liệu ground truth để tính đầy đủ Precision, Recall và F1 cho toàn bộ lần chạy D3.
5. Do vấn đề mã hóa và giới hạn đầu ra, chưa xác định được đầy đủ số phiên `KET_LUAN` và `SLM_BINH_THUONG` trên log riêng của Dũng.
6. Kết quả 12/21 và 2/21 thuộc bộ dữ liệu phát triển của Thiên; không gộp các kết quả này với 72 mục trích xuất từ log riêng của Dũng.
