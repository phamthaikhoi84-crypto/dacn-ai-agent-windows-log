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

Cập nhật tối T6 4/12 (hạn chính). D3 của Dũng đang sửa theo góp ý, gộp trong hạn bù CN 6/12.

| Việc | Trạng thái | Commit / file |
|---|---|---|
| K1 vòng lặp điều tra | Xong | `e9130be`, `4802495`, `5e2450a`; `src/dieu_tra.py` |
| K2 chỉnh trên bộ phát triển, thử ngưỡng 0,3 | Xong, giữ ngưỡng 0,5 | `1b52fa2`, `f9c8800`; `docs/ket-qua/tuan8-k2-vong-lap.md` |
| K3 precision, recall, F1, thời gian; bảng phiên | Xong | `f37ac74`, `831fae5`, `27b3496` |
| K4 demo | Xong, có video | `cad7a18`, `c8f7b5a`, `087e359`; `docs/demo.md`; video https://youtu.be/6STfGPau76Q |
| K5 dấu vết T1547.001 | Xong | `2850f3e`, `1f9e704` |
| K6 máy lạ thứ hai | Xong, đã đo | `0e8b629`, `3c3c3b4`; `docs/ket-qua/tuan8-k6-may-la-thu-hai.md` |
| Đo cuối (kéo về tuần 8) | Xong | tag `khoa-do-cuoi-tuan8` (`322a3ef`); `3f301ab`, `a230a38`, `043e1b7`; `docs/ket-qua/tuan8-do-cuoi.md` |
| K7 `tuan-8.md`, `ai-logs/` | Xong | file này |
| T1 dữ liệu fine-tune | Xong: 60 mẫu tấn công, không có mẫu BINH_THUONG | `821ebea`, `2b1345b`, `6214afb` |
| T2 Sigma trên bộ phát triển | Xong | `add774c`, `902ef99`, `e0bf6f8`, `ffb690d`, `585bf50`; `tuan8-cau-hinh-sigma.md`, `tuan8-ket-qua-sigma.md` |
| T2 Sigma đo cuối | Xong | `6fdf4b0`, `bb99f2a`; `docs/ket-qua/tuan8-do-cuoi-sigma.md` |
| T3 chương Phương pháp | Xong bản nháp | `2f3c8ae`; `docs/bao-cao/phuong-phap.md` |
| D1 fine-tune | Xong | số liệu ở `docs/bao-cao/phuong-phap.md` mục 4 (`9c59739`, `8e7aa28`) |
| D2 trước / sau fine-tune | Xong (đo trên laptop Khôi) | `322a3ef`; `docs/ket-qua/tuan8-d2-fine-tune.md` |
| D3 tài liệu SLM | Xong | `41f6f73`, nhánh `tuan8-dung-d3b` (`72d4626`); `docs/ket-qua/tuan8-phan-tich-loi-slm.md`, `D3-danh-gia-prompt-moi.md` |

### Vòng lặp điều tra (K1, K2)

- Mỗi lượt SLM chọn một trong 5 công cụ (`tra_event_id`, `tra_mitre`, `lay_log_quanh`, `kiem_dau_vet`, `ket_luan`),
  Python chạy công cụ và trả kết quả, tối đa 6 lượt. Khuôn JSON của Ollama ép đúng định dạng hành động; hành động gọi
  lặp lại bị khóa; 2 lượt cuối chỉ được `ket_luan`. Bước kiểm chứng giữ nguyên: mã phải nằm trong ứng viên, đủ dấu vết
  bắt buộc, bằng chứng có thật trong log.
- Bộ phát triển (21 phiên tấn công, 3.099 phiên bình thường), phi4-mini gốc. Lần 1 mất 3 phiên tấn công: lời từ chối
  của bước kiểm chứng gợi ý BINH_THUONG, và BINH_THUONG luôn được nhận. Sửa: lời từ chối chỉ ra dòng dấu vết, không gợi
  ý BINH_THUONG; khi có ứng viên đủ dấu vết thì hỏi lại một lần. Lần 2: 11/21, báo nhầm 9 (0,29%), F1 0,537; không SLM
  12/21, báo nhầm 10, F1 0,558.
- Ngưỡng vào vòng lặp 0,3: không SLM bắt thêm 1 phiên nhưng thêm 1 sai mã, báo nhầm 10 lên 14; vòng lặp F1 0,465. Không
  đạt điều kiện đã chốt ngày 29/11 nên giữ 0,5.

### Fine-tune (T1, D1, D2)

- Dữ liệu: 60 mẫu tấn công từ log huấn luyện (Splunk), 8 kỹ thuật. Bản đầu có mẫu BINH_THUONG nhưng kiểm tra lại thấy lẫn
  phiên tấn công thật nên bỏ.
- QLoRA phi4-mini trên Colab T4: 3 epoch, loss 0,342 → 0,029 → 0,009, 45 phút, VRAM đỉnh 8,74 GB. Chuyển GGUF Q4_K_M,
  nạp vào Ollama (`phi4mini-tuan8`).
- Bộ phát triển: hỏi một lần 1/21 lên 12/21 (F1 0,080 lên 0,571); vòng lặp 11/21 lên 12/21 (F1 0,537 lên 0,585). Bản
  fine-tune cho kết quả trùng với không SLM ở 3.150/3.152 phiên: nó học chọn ứng viên đủ dấu vết, đúng như dữ liệu dạy,
  chứ không học phân biệt tấn công với bình thường.

### Sigma (T2)

- Hayabusa, bộ luật mặc định, mức cảnh báo medium trở lên, chốt trước khi chạy (`tuan8-cau-hinh-sigma.md`). Gán cảnh báo
  vào phiên của agent theo (file, Event ID, UtcTime), tính đúng kỹ thuật qua `MitreTags`.
- Bộ phát triển: 15/21, 2 sai mã, báo nhầm 5,00% (155/3.099), F1 0,155.

### Đo cuối (kéo về tuần 8)

Tối T5 3/12 đủ ba điều kiện (vòng lặp ổn, fine-tune có số, Sigma chạy được), nên khóa cấu hình bằng tag
`khoa-do-cuoi-tuan8`: mẫu chuỗi bản 1, ngưỡng 0,5, 3 ứng viên, vòng lặp 6 lượt, luật Startup tắt, dấu vết sau K5. Cấu hình
khóa đo bộ thử đúng một lần, không chỉnh gì sau khi xem kết quả.

Bộ thử, chỉ file chưa dùng để chỉnh agent (29 phiên tấn công, 3.290 phiên bình thường):

| Cách | Đúng | Báo nhầm | Precision | Recall | F1 | Giây TB/phiên |
|---|---|---|---|---|---|---|
| Sigma (Hayabusa) | 15/29 | 4,53% (149) | 0,091 | 0,517 | 0,155 | - |
| Không SLM (luật + dấu vết) | 7/29 | 0,55% (18) | 0,280 | 0,241 | 0,259 | 0,35 |
| Vòng lặp, phi4-mini gốc | 7/29 | 0,49% (16) | 0,304 | 0,241 | 0,269 | 1,27 |
| Vòng lặp, phi4-mini fine-tune | 6/29 | 0,15% (5) | 0,545 | 0,207 | 0,300 | 1,13 |

Máy lạ thứ hai (K6): 1.332 phiên trong 8 ngày, nhóm chưa xem log trước khi đo. Báo nhầm 5 / 3 / 2 phiên (không SLM /
vòng lặp gốc / fine-tune). Cả 5 là T1059.001 do dấu vết khớp tham số `-NoProfile` của lệnh PowerShell hỏi thông tin máy.

Đọc kết quả:

1. Recall của agent thấp: 22 phiên bỏ sót thì 17 dừng ở bước 2 (mẫu chuỗi không khớp), mất trắng T1021.001, T1136.001,
   T1547.001 và 3/4 phiên T1105. SLM chỉ được gọi sau bước 3 nên không cứu được các phiên này.
2. SLM gốc hay fine-tune đều không phát hiện thêm phiên nào. Báo nhầm giảm là do bước kiểm chứng và giới hạn lượt: SLM
   chọn ứng viên thiếu dấu vết, bị chặn rồi hết lượt. Không lần nào SLM trả BINH_THUONG. Bản fine-tune mất 1 phiên tấn
   công thật theo đúng cơ chế đó.
3. So với Sigma: Sigma bắt gấp đôi nhưng báo nhầm gấp khoảng 8–30 lần (149 so với 18 / 16 / 5); F1 của agent cao hơn. Sigma hơn ở T1547.001 và
   T1105, vì luật Sigma bắt từng sự kiện đơn lẻ còn agent chặn các phiên này ở bước 2.
4. Với ngưỡng 0,5 (cấu hình đã khóa), agent không có kết luận sai mã nào trên bộ phát triển, bộ thử và máy lạ
   thứ hai.

### Demo (K4)

- `docs/demo.md`: đưa log T1 (chuỗi 6 kỹ thuật) và file Dumpert vào agent, in từng lượt điều tra (công cụ SLM chọn, kết
  quả trả về, lý do), ví dụ bước kiểm chứng chặn kết luận sai của SLM, bước [6] viết cảnh báo kèm giải thích
  (`agent.py --canh-bao`). Ảnh `docs/hinh/demo-t1-1.png`, `demo-t1-2.png` đã che tên máy và người dùng.
- Video demo theo yêu cầu thầy (nhắn 3/12): https://youtu.be/6STfGPau76Q, 12 phút 40 giây, có thuyết minh, quay ngày 6/12. Gồm giới
  thiệu, sáu bước của agent, hai kịch bản chạy thật (log T1 và Dumpert), kết quả đo cuối so với Sigma, kết luận.

### D3 (Dũng)

- Bản `b4abd7c` có bảng đếm công cụ theo từng lượt: trên bộ thử, bản fine-tune gần như bỏ `kiem_dau_vet` (2/35 phiên,
  bản gốc 26/35), tra `id=10` ở 69/71 lần gọi `tra_event_id`, rồi kết luận đúng mã vừa tra ở `tra_mitre`.
- Đã sửa theo góp ý (gộp `41f6f73`): 8 phiên Lenovo trên máy Khôi là phiên bình thường, bản gốc kết luận ở 7 phiên là
  báo nhầm, bản fine-tune chỉ vô tình tránh được do bị kiểm chứng chặn; thêm dòng Sigma bộ thử.
- D1 chạy lại bản sửa thiếu VRAM (chỉ tính logits ở vị trí đáp án): loss 0,324 → 0,031 → 0,008, 25,5 phút, VRAM đỉnh
  8,41 GB; loss tự tính khớp loss Hugging Face. Adapter lần này để riêng; mọi số đo dùng adapter lần đầu.
- Dũng gộp 2 file trùng thành `docs/ket-qua/D3-danh-gia-prompt-moi.md` (cách hỏi bản 2 tuần 6: 12/21 xuống 2/21, kèm bảng
  theo kỹ thuật). Bảng đếm lỗi theo kỹ thuật và Event ID từ dữ liệu đo cuối ở `tuan8-phan-tich-loi-slm.md` mục 7: báo
  nhầm chỉ ở 3 kỹ thuật có dấu vết là Event 1 và Event 13 (không SLM 23, vòng lặp gốc 19, fine-tune 7 trên 4.622
  phiên); lỗi chính của SLM là chọn ứng viên thiếu dấu vết, nhất là T1070.001 và T1003.001.

## Nội dung ghi phiếu tiến độ

Phiếu tuần 8 (30/11 – 6/12/2026), 4 dòng:

- Vòng lặp điều tra: SLM tự gọi công cụ
- Fine-tune phi4-mini, so trước / sau
- So sánh Sigma, chỉ số P/R/F1, demo
- Đo cuối bộ thử và máy lạ thứ hai

## Kết luận tạm

- Agent đã là vòng lặp điều tra như thầy yêu cầu: SLM tự gọi công cụ, lặp đến khi kết luận qua được bước kiểm chứng,
  in từng lượt để demo.
- Câu hỏi cốt lõi của đề tài: trên bộ phát triển, bộ thử và máy lạ thứ hai, SLM (gốc hay fine-tune) không phát hiện tốt
  hơn luật + dấu vết. Phần SLM "giảm báo nhầm" đến từ bước kiểm chứng và giới hạn lượt, không phải SLM nhận ra hoạt
  động bình thường.
- Fine-tune có tác dụng rõ với cách hỏi một lần (F1 0,080 lên 0,571 trên bộ phát triển) nhưng mô hình học lại quy tắc của
  luật; muốn SLM phân biệt được bình thường thì cần mẫu BINH_THUONG đúng, mà log của nhóm gần như không có.
- So với Sigma, agent báo nhầm ít hơn nhiều, bỏ sót nhiều hơn. Điểm yếu chính vẫn là bước 2.

## Hạn chế cần ghi rõ

- Bộ thử đã được đo ở tuần 5 và tuần 6 với cấu hình cũ (`tuan5-lan4-hai-che-do.md`, `tuan6-lan6-*.md`,
  `tuan6-k3-slm-*.md`), nên nhóm đã biết trước các phiên bỏ sót và báo nhầm của bộ thử. Từ tuần 6 mọi chỉnh sửa làm
  trên bộ phát triển; luật Startup (thiết kế sau khi đọc bộ thử) để tắt. Đo cuối là lần duy nhất của cấu hình đã khóa,
  không phải lần đầu nhìn thấy bộ thử. Máy lạ thứ hai là phép đo duy nhất trên dữ liệu chưa ai xem.
- Bộ thử nhỏ: 29 phiên tấn công từ 19 file evtx-samples; khoảng tin cậy 95% của recall 7/29 là 12–42%.
- Fine-tune: 60 mẫu, không có mẫu bình thường, theo định dạng hỏi một lần; dùng trong vòng lặp là khác định dạng lúc
  huấn luyện.
- Script ghép Sigma có lỗi đường dẫn thư mục con, Thiên sửa trước khi có số hợp lệ (ghi trong `tuan8-do-cuoi-sigma.md`).
- Dấu vết T1059.001 khớp `-NoProfile` một mình, gây cả 5 báo nhầm trên máy lạ thứ hai; không sửa vì cấu hình đã khóa.
- Quy ước commit chưa đều: 4 commit sửa trên web đẩy thẳng `main` (`a217c25`, `7b4b2de` tên "Update phuong-phap.md");
  một số commit có tác giả `unknown` do chưa đặt `user.name`.

## Việc tuần 9

- Gộp D3 sau khi sửa (hạn bù CN 6/12).
- Báo cáo đủ chương: thêm chương Kết quả (đo cuối, Sigma, máy lạ thứ hai), Mở đầu, Kết luận; dọn `docs/phuong-phap.md`,
  `docs/danh-gia.md` cũ trùng tên với file trong `docs/bao-cao/`.
- Không đo lại bộ thử, không chỉnh cấu hình đã khóa.

## Dùng AI

- Claude (Anthropic) hỗ trợ Khôi viết `src/dieu_tra.py`, phần vòng lặp và bước [6] trong `agent.py`, chỉ số trong
  `danh_gia.py`, `src/bang_phien.py`, sửa dấu vết T1547.001; xem và góp ý T1, T2, T3 của Thiên và D1 của Dũng (kèm
  script sửa lỗi thiếu VRAM); hướng dẫn chuyển mô hình sang GGUF và nạp vào Ollama; phân tích kết quả và viết các file
  `docs/ket-qua/tuan8-*.md` của Khôi, `docs/demo.md` và phần kết quả tuần này. Mọi lần chạy (K1 trên Dumpert và log T1,
  K2, D2, đo cuối, máy lạ thứ hai) do Khôi chạy trên máy thật; số liệu lấy từ `bang.md`, `ket_qua_phien.csv` và chi
  tiết từng lượt do nhóm tự chạy, không do AI tạo. Chi tiết trong `ai-logs/`.
