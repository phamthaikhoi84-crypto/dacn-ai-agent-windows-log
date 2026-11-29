# Tuần 8 (30/11 – 6/12/2026)

## Nhận xét của thầy về tuần 7 (29/11/2026)

Tóm tắt nhận xét thầy gửi trong nhóm lớp:

- Nhóm cập nhật đều, đã có kết quả D1–D3. Nhưng hiện mô hình mới chỉ phân loại, **chưa phải agent**: agent phải **tự gọi công cụ** (tra Event ID, tra MITRE, lấy log liên quan quanh thời điểm nghi vấn) và **lặp đến khi đủ bằng chứng** mới kết luận.
- So sánh: đặt agent cạnh cách **chỉ dùng luật hoặc Sigma** trên cùng bộ log Windows, và so sánh **trước / sau fine-tune**. Chỉ số: **precision, recall, F1, tỷ lệ báo nhầm, thời gian mỗi log**.
- Giải thích vì sao D3 khác D1, sai nhiều ở loại sự kiện nào.
- Fine-tune đã lùi sang tuần 8 thì **tuần 8 phải có số, không lùi tiếp**.
- **Demo chưa có:** làm kịch bản đưa log tấn công vào, agent điều tra từng bước rồi ra cảnh báo kèm giải thích.
- Nhiều file đang tải lên bằng "Add files via upload": commit phải ghi rõ nội dung.
- Đánh giá chung các nhóm: hầu như chưa có phần hành động và demo, chậm so với tiến độ.

## Mục tiêu tuần

1. **Vòng lặp điều tra:** biến bước 4 thành agent thật. SLM tự chọn công cụ, Python chạy công cụ và trả kết quả, lặp đến khi SLM kết luận và kết luận qua được bước kiểm chứng.
2. **Fine-tune có số** trên bộ phát triển (trước / sau).
3. **Đường so sánh Sigma** chạy được trên bộ phát triển.
4. **Precision, recall, F1, tỷ lệ báo nhầm, thời gian mỗi phiên** trong `danh_gia.py`.
5. **Demo bản đầu:** log tấn công T1 qua vòng lặp, in từng bước điều tra.
6. **Tài liệu SLM dễ đọc:** phân tích lỗi theo kỹ thuật và loại sự kiện.

Quy tắc giữ nguyên: mọi chỉnh sửa vòng lặp, cách hỏi, ngưỡng làm trên **bộ phát triển**. Tuần 8 **không đo bộ thử**, trừ khi đủ điều kiện kéo đo cuối về sớm (mục "Đo cuối").

**Hạn:** hạn chính **tối T6 4/12**, hạn bù **CN 6/12**.

## Hai quyết định đã chốt (29/11)

- **Đo cuối dời sang tuần 9.** Nếu đến **tối T5 3/12** vòng lặp đã chạy ổn trên bộ phát triển, fine-tune đã có số và Sigma đã chạy được, thì khóa cấu hình và đo cuối ngay T6 4/12 – CN 6/12.
- **Giữ bước 1–3 làm bộ lọc trước vòng lặp, nhưng thử nới cửa vào.** Chỉ phiên có ứng viên mới vào vòng điều tra, vì đây là cách SOC làm: lớp phát hiện rẻ chạy liên tục, lớp điều tra chỉ xử lý phiên nghi vấn. Bỏ bộ lọc thì SLM phải điều tra mọi phiên: bộ thử 3.319 phiên mất khoảng 8 ngày CPU, không theo dõi trực tiếp được. Điểm yếu của bộ lọc là phiên bị bước 2 bỏ sót không bao giờ được điều tra, nên thử hạ ngưỡng vào vòng lặp (ví dụ 0,3 thay vì 0,5). Chỉ dùng ngưỡng nới nếu trên bộ phát triển nó **tốt hơn** ngưỡng 0,5 (phát hiện nhiều hơn, báo nhầm trên log bình thường không tăng).

## Thiết kế vòng lặp điều tra

- **Đầu vào:** phiên đã qua bước 1–3, kèm ứng viên, điểm và trạng thái dấu vết.
- **Mỗi lượt** SLM trả về đúng một hành động dạng JSON (nhóm tự định dạng, không dùng framework, chạy được với cả 4 SLM):

| Hành động | Python làm gì |
|---|---|
| `tra_event_id(id)` | Trả ý nghĩa Event ID (bảng soạn sẵn cho các Event ID Sysmon và 4104 nhóm dùng) |
| `tra_mitre(ma)` | Trả tên, mô tả ngắn và dấu vết bắt buộc của kỹ thuật (từ bảng 8 kỹ thuật) |
| `lay_log_quanh(thoi_diem, phut)` | Lấy sự kiện từ DuckDB cùng máy, cùng LogonId, trong khoảng ± phút |
| `kiem_dau_vet(ma)` | Chạy dấu vết bắt buộc của kỹ thuật trên phiên (`dau_vet.py`) |
| `ket_luan(ma hoặc BINH_THUONG, bang_chung, giai_thich)` | Kết thúc vòng lặp |

- **Tối đa 6 lượt.** Hết lượt mà chưa kết luận thì ghi CHƯA XÁC NHẬN.
- **Bước kiểm chứng giữ nguyên:** `ket_luan` chỉ thành KẾT LUẬN khi mã nằm trong ứng viên, đủ dấu vết bắt buộc và bằng chứng có thật trong log. Không qua thì trả lý do cho SLM, SLM được điều tra tiếp trong số lượt còn lại.
- **Mỗi lượt in ra màn hình và ghi `chi_tiet.txt`:** hành động, kết quả công cụ, giải thích của SLM. Đây cũng là phần demo "điều tra từng bước".
- Chế độ không SLM giữ nguyên để so sánh.

## Cách so sánh và chỉ số

| Cách | Mô tả |
|---|---|
| Sigma | Luật Sigma công khai (SigmaHQ) chạy bằng Hayabusa hoặc Chainsaw, chọn bộ luật và mức cảnh báo **trước khi** chạy, không chỉnh theo kết quả |
| Luật + dấu vết (không SLM) | Bước 1–3 và 5 của agent, không gọi SLM |
| Agent, SLM gốc | Vòng lặp điều tra với phi4-mini gốc |
| Agent, SLM fine-tune | Vòng lặp điều tra với phi4-mini sau fine-tune |

Tính theo **phiên**:
- TP: phiên tấn công có KẾT LUẬN đúng mã.
- FN: phiên tấn công không có KẾT LUẬN đúng mã.
- FP: phiên bình thường bị KẾT LUẬN, cộng phiên tấn công bị kết luận sai mã.
- Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1.
- Tỷ lệ báo nhầm = FP trên số phiên bình thường.
- Thời gian trung bình mỗi phiên và mỗi file.

Bộ thử có 29 phiên tấn công so với 3.290 phiên bình thường, nên precision phụ thuộc nhiều vào tỉ lệ này; báo cáo ghi cả tỷ lệ báo nhầm để đọc cho đúng. Cảnh báo Sigma được gán vào phiên theo máy và thời gian, để đo cùng đơn vị với agent.

## Phân công

### Khôi (agent, đo, demo)

| Việc | Xong khi |
|---|---|
| K1. Vòng lặp điều tra (`src/dieu_tra.py`, gọi từ `agent.py`), 5 công cụ ở trên, tối đa 6 lượt, giữ bước kiểm chứng | Chạy được trên Windows với phi4-mini trên file Dumpert và log T1, in từng lượt |
| K2. Chỉnh vòng lặp trên bộ phát triển; thử ngưỡng vào vòng lặp 0,5 và mức nới | Bảng trên bộ phát triển: không SLM / vòng lặp 0,5 / vòng lặp ngưỡng nới, kèm báo nhầm trên log bình thường (Dũng, Thiên tuần 1) |
| K3. `danh_gia.py` tính precision, recall, F1, tỷ lệ báo nhầm, thời gian mỗi phiên; xuất bảng phiên (file, phiên, máy, bắt đầu, kết thúc) cho Thiên gán cảnh báo Sigma | Có trong `bang.md` khi chạy trên bộ phát triển |
| K4. Demo: `docs/demo.md`, kịch bản đưa log T1 vào, agent điều tra từng bước, ra cảnh báo kèm giải thích; ảnh đã che tên | Thầy đọc `docs/demo.md` hiểu được agent làm gì từng bước |
| K5. Dấu vết T1547.001: bỏ thao tác xóa giá trị (cần EventType), khớp `\run\` và `\runonce\` thay vì "chứa `\run`" | Thử lại trên máy thật: `reg delete` không còn bị kết luận |
| K6. Máy lạ thứ hai: khoảng 1/12 xin log, gửi lệnh gỡ Sysmon | Có file log, chưa chạy (để đo cuối) |
| K7. `tuan-8.md` kết quả, `ai-logs/` (bổ sung tuần 3–5 và tuần 8) | Đã push |

### Thiên (dữ liệu, Sigma, báo cáo)

| Việc | Xong khi |
|---|---|
| T1. Dữ liệu fine-tune: từ **log huấn luyện** (`nhan-file.csv`, Splunk), chạy bước 1–3 lấy ứng viên và dòng log; đầu vào là prompt của bước kết luận, đầu ra là JSON đúng mã kèm dòng bằng chứng; thêm phiên bình thường từ log huấn luyện với đáp án BINH_THUONG. **Không** dùng bộ thử, bộ phát triển, log T1 | **T3 1/12:** file `.jsonl` gửi Dũng; ghi số mẫu mỗi kỹ thuật vào `docs/ket-qua-huan-luyen.md` |
| T2. Sigma: cài Hayabusa hoặc Chainsaw, chọn bộ luật SigmaHQ và mức cảnh báo, ghi lại trước khi chạy; chạy trên **bộ phát triển** và log bình thường; gán cảnh báo vào phiên bằng bảng phiên của Khôi | Bảng Sigma trên bộ phát triển cùng chỉ số với agent; script để đo cuối chạy lại được |
| T3. Báo cáo: thêm chương Phương pháp (5 bước, vòng lặp điều tra, cách so sánh) | Nháp trong `docs/bao-cao/` |

### Dũng (SLM, fine-tune)

| Việc | Xong khi |
|---|---|
| D1. Fine-tune LoRA **phi4-mini** trên Colab với dữ liệu của Thiên (dự phòng: llama3.2:3b nếu phi4-mini không chạy được trên Colab); ghi loss, thời gian, cấu hình | **T4 2/12:** có mô hình |
| D2. Đưa mô hình vào Ollama (xuất GGUF, `ollama create`), đo trước / sau trên bộ phát triển. Không nạp được vào Ollama thì chạy thẳng trên Colab với cùng prompt và cùng bộ phát triển | **T5 3/12:** bảng trước / sau. **Không được ghi "bỏ" hay "lùi tiếp"** |
| D3. Viết lại tài liệu SLM thành một file dễ đọc `docs/ket-qua/tuan8-phan-tich-loi-slm.md`: D1, D2, D3 là việc gì (không phải phiên bản mô hình); SLM sai nhiều ở kỹ thuật nào, loại sự kiện (Event ID) nào, vì sao (dùng số tuần 6 và cách hỏi bản 2); gộp 2 cặp file trùng | Thầy đọc trả lời được câu "vì sao D3 khác D1, sai ở loại sự kiện nào" |

**Quy tắc commit cho cả nhóm:**
- Không dùng "Add files via upload".
- Dùng `git add`, `git commit -m "Tuan 8 D1: <nội dung cụ thể>"`, push lên **nhánh riêng**, Khôi xem rồi gộp.
- Mỗi người đặt `git config --global user.name "<tên>"`.
- Dũng chỉ sửa `slm.py` và tài liệu của mình.

## Mốc trong tuần

| Ngày | Khôi | Thiên | Dũng |
|---|---|---|---|
| T2 30/11 | K1 bắt đầu; gửi bảng phiên | T1 dữ liệu fine-tune | Chuẩn bị notebook Colab, chạy thử với vài mẫu |
| T3 1/12 | K1 chạy được trên Windows; K6 xin log máy lạ | **T1 xong**, gửi Dũng | D1 bắt đầu train |
| T4 2/12 | K2 chỉnh trên bộ phát triển; K3 | T2 Sigma trên bộ phát triển | D1 xong, có mô hình |
| T5 3/12 | K2 thử ngưỡng nới; K5; **xét điều kiện kéo đo cuối** | T2 xong | D2 bảng trước / sau |
| **T6 4/12 (hạn chính)** | K4 demo bản đầu | T3 nháp chương Phương pháp | D3 tài liệu |
| T7 5/12 – **CN 6/12 (hạn bù)** | Đo cuối nếu đủ điều kiện; `tuan-8.md`, `ai-logs/` | Việc còn dở | Việc còn dở |

## Đo cuối

- **Mặc định: tuần 9.** Trên bộ thử, đúng một lần, cho 4 cách ở mục "Cách so sánh", cộng log máy lạ thứ hai.
- **Kéo về tuần 8** nếu tối T5 3/12 đủ cả ba: vòng lặp ổn trên bộ phát triển, fine-tune có số, Sigma chạy được. Khi đó khóa cấu hình (mô hình mẫu chuỗi bản 1, cách hỏi, ngưỡng vào vòng lặp, luật Startup, dấu vết T1547.001) rồi đo T6–CN.
- Nếu fine-tune xong sau khi đã đo cuối thì thêm một dòng cho mô hình fine-tune, giữ nguyên mọi phần khác của cấu hình; không chỉnh gì theo bộ thử.

## Lộ trình còn lại

| Tuần | Mục tiêu |
|---|---|
| 8 (30/11 – 6/12) | Vòng lặp điều tra, fine-tune có số, Sigma, chỉ số P/R/F1, demo bản đầu |
| 9 (7/12 – 13/12) | Đo cuối (nếu chưa đo), video demo, báo cáo đủ chương |
| 10 (14/12 – 20/12) | Slide, sửa báo cáo theo góp ý, nộp |

Giao diện Streamlit hạ ưu tiên: thầy cần demo agent điều tra từng bước, demo dòng lệnh in rõ từng lượt đáp ứng được. Làm giao diện khi phần chính đã xong.

## Kết quả

(Điền cuối tuần.)
