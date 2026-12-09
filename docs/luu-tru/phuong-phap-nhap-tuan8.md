# Phương pháp phát hiện hành vi tấn công

> **Bản lưu trữ (trước đây là `docs/bao-cao/phuong-phap.md`): nháp chương Phương pháp tuần 7–8, đã viết lại thành `docs/bao-cao/chuong-2-co-so-ly-thuyet.md`, mục 2.5. Chỗ đã lỗi thời trong bản này: mục 5 ghi "bộ thử chỉ đo một lần" (thực tế bộ thử đã đo ở tuần 5–6 với cấu hình cũ, chỉ cấu hình khóa tuần 8 đo một lần); mục 4 bước [4] ghi "tuần 8 mới chạy thật với phi4-mini" nhưng không nhắc lần so sánh 4 SLM tuần 6.**

Bản nháp chương Phương pháp (T3), tuần 8 — bản 3, sau góp ý của Khôi (2/12/2026), cập nhật theo hệ thống tuần 8 (K1/K4/K5) và kết quả huấn luyện D1 đã xác minh.

## 1. Định nghĩa hành vi

Một dòng log Sysmon chỉ là một hành động lẻ (ví dụ Event ID 1 "cmd.exe chạy rundll32.exe"). **Hành vi** là một chuỗi hành động có thứ tự, thỏa đồng thời:

| Điều kiện | Cách xác định trong log |
|---|---|
| Cùng máy | Trường `Computer` |
| Cùng phiên đăng nhập | Trường `LogonId` (lấy từ Event ID 1 của tiến trình, hoặc theo cả cây tiến trình nếu không có) |
| Hoặc cùng cây tiến trình | `ProcessGuid` và `ParentProcessGuid` |
| Có thứ tự, sát nhau về thời gian | Hai sự kiện liên tiếp cách nhau không quá 300 giây |

Dùng thêm `LogonId` (không chỉ cây tiến trình) vì kẻ tấn công có thể nhờ dịch vụ khác chạy hộ lệnh, làm đứt quan hệ cha-con.

## 2. Quy trình 6 bước

Trước khi vào vòng 6 bước, file .evtx được đọc và chuẩn hóa về bảng chung `su_kien` trong DuckDB (thời gian, Event ID, máy, tiến trình thực hiện, tiến trình cha, dòng lệnh, người dùng, LogonId, đối tượng bị tác động, quyền truy cập) — thực hiện bởi `src/doc_log.py`.

Với mỗi phiên hoạt động, agent đi qua 6 bước (tên và bảng theo `docs/demo.md` mục 1):

| Bước | Làm gì | Ai làm |
|---|---|---|
| [1] Gom phiên | Gom sự kiện Sysmon theo máy, LogonId, cây tiến trình | Python |
| [2] So khớp chuỗi | Đổi sự kiện thành ký hiệu hành vi, chấm điểm với mẫu chuỗi đã train, lấy tối đa 3 kỹ thuật ứng viên; điểm dưới 0,5 thì coi là bình thường | Python |
| [3] Dấu vết bắt buộc | Truy vấn DuckDB tìm dấu vết bắt buộc của từng ứng viên | Python + DuckDB |
| [4] Vòng lặp điều tra | SLM tự chọn công cụ mỗi lượt (tra Event ID, tra MITRE, lấy log quanh, kiểm dấu vết, kết luận), tối đa 6 lượt | SLM chọn, Python chạy công cụ |
| [5] Kiểm chứng | Kết luận chỉ được nhận khi mã nằm trong ứng viên, đủ dấu vết, và dòng bằng chứng có thật và là dòng dấu vết. Sai thì trả lý do để SLM điều tra tiếp | Python |
| [6] Cảnh báo | Sau khi đã kết luận, SLM viết giải thích và đề xuất ứng phó từ các dòng bằng chứng đã kiểm chứng | SLM |

Bước [6] chỉ bật khi demo (`--canh-bao`), chạy sau khi đã kết luận nên không đổi kết luận.

Vòng lặp chạy lại sau mỗi sự kiện mới chỉ đúng ở chế độ phát lại/theo dõi trực tiếp (`--phat-lai`, `src/theo_doi.py`) — đây là cách agent phát hiện sớm. Khi đo chính thức (`src/danh_gia.py`), agent xét mỗi phiên một lần trên cả phiên, không chạy lại theo từng sự kiện (chạy lại cả vòng lặp mỗi sự kiện quá chậm trên CPU khi đo số lượng lớn).

### Bước [1]. Gom phiên
Dựng cây cha-con từ Event ID 1, gắn LogonId cho mọi sự kiện, gom theo máy + LogonId, tách phiên khi hai sự kiện liên tiếp cách nhau quá 300 giây (ngưỡng chọn từ tuần 2, chưa thử nghiệm lại các ngưỡng khác).

### Bước [2]. So khớp chuỗi
Mỗi sự kiện đổi thành ký hiệu hành vi, bỏ chi tiết đổi giữa các lần tấn công (PID, GUID, đường dẫn cụ thể), giữ loại hành động + đối tượng: `TAO_TIEN_TRINH`, `KET_NOI_MANG`, `NAP_DLL`, `MO_BO_NHO`, `TAO_FILE`, `SUA_REGISTRY`, `CHAY_SCRIPT_POWERSHELL`... Các bước lặp liên tiếp được gộp (ví dụ `MO_BO_NHO:lsass.exe (x2)`). Không dùng trường `RuleName` của Sysmon — dùng nó để nhận diện chẳng khác gì nhìn đáp án.

Chuỗi ký hiệu được so với các chuỗi mẫu học từ dữ liệu có nhãn (`models/mau_chuoi.json`), chấm điểm giống nhau cho từng kỹ thuật. Ứng viên là tối đa 3 kỹ thuật điểm cao nhất; ngưỡng 0,5 là điều kiện để phiên đi tiếp bước [3], chỉ ứng viên đạt ngưỡng mới được xét — không có ứng viên nào đạt ngưỡng thì coi là bình thường, dừng ở đây.

Luật Startup (**mặc định TẮT**; mọi số liệu tuần 8 đo khi tắt luật này) hỗ trợ bước này khi chuỗi mẫu học được còn quá ngắn/chung chung: nếu bật, phiên có sự kiện tạo file trong thư mục Startup được thêm ứng viên T1547.001 dù điểm so khớp dưới ngưỡng. Luật này được thiết kế sau khi đã xem bộ thử nên không phải kiểm định độc lập.

### Bước [3]. Dấu vết bắt buộc
Mỗi kỹ thuật trong 8 kỹ thuật có danh sách dấu vết bắt buộc. Một kỹ thuật được coi là **đủ dấu vết** khi **mọi** dấu vết trong danh sách của nó đều tìm thấy (hiện mỗi kỹ thuật có một dấu vết, ví dụ T1003.001 cần tiến trình đích là `lsass.exe` khi mở bộ nhớ). Bước này chỉ tra cứu và trả về danh sách dấu vết tìm được cho từng ứng viên; quyết định kết luận nằm ở bước [5].

Dấu vết T1547.001 (cập nhật K5, tuần 8): chỉ tính sự kiện **ghi giá trị** (Event 13) vào đúng một trong các khóa `Run`, `RunOnce`, `RunOnceEx`, `RunServices`, `RunServicesOnce` (theo danh sách MITRE), hoặc tạo file mới trong thư mục Startup. Sự kiện **xóa giá trị** (Event 12) không còn tính là dấu vết; khóa `RunNotification` (do Windows tự ghi) cũng không còn khớp.

### Bước [4]. Vòng lặp điều tra

SLM điều tra phiên nghi vấn qua nhiều lượt; mỗi lượt SLM trả về đúng một hành động dạng JSON, Python chạy công cụ tương ứng rồi trả kết quả cho lượt sau. Không dùng framework (LangChain, LangGraph): nhóm tự viết vòng lặp (`src/dieu_tra.py`), gọi thẳng Ollama và ép định dạng JSON bằng tham số `format`, thiết kế để chạy được với cả 4 SLM; tuần 8 mới chạy thật với phi4-mini.

| Công cụ | Python làm gì |
|---|---|
| `tra_event_id(id)` | Trả ý nghĩa Event ID |
| `tra_mitre(ma)` | Trả tên, mô tả, dấu vết bắt buộc và hoạt động bình thường dễ nhầm của kỹ thuật |
| `lay_log_quanh(thoi_diem, phut)` | Lấy thêm sự kiện từ DuckDB cùng máy, cùng LogonId, trong ± phút |
| `kiem_dau_vet(ma)` | Chạy dấu vết bắt buộc của kỹ thuật trên phiên, cho biết dấu vết ở dòng nào |
| `ket_luan(ma hoặc BINH_THUONG, bang_chung)` | Kết thúc, nếu qua kiểm chứng |

Ở lượt đầu SLM chỉ nhận ứng viên, điểm khớp chuỗi và khoảng 30 dòng log quanh chỗ nghi vấn; nó phải tự gọi `kiem_dau_vet` mới biết phiên có đủ dấu vết hay không.

Kiểm chứng nằm trong `ket_luan` (chi tiết ở bước [5]). Tối đa 6 lượt; hết lượt thì ghi CHƯA XÁC NHẬN.

Các cơ chế tự chặn lỗi, thêm sau khi chạy thật với phi4-mini (tuần 8):
- Gọi lặp một hành động thì hành động đó bị khóa (gỡ khỏi danh sách hành động được phép).
- Hai lượt cuối chỉ được gọi `ket_luan`, bắt buộc có mã và số dòng bằng chứng.
- SLM kết luận BINH_THUONG trong khi DuckDB xác nhận đủ dấu vết thì bị hỏi lại một lần, kèm các dòng dấu vết; SLM phải nêu hoạt động hợp lệ cụ thể hoặc kết luận mã. Lần thứ hai thì chấp nhận, và phiên vẫn ghi CHƯA XÁC NHẬN để người phân tích xem lại.

### Bước [5]. Kiểm chứng
Kết luận một kỹ thuật chỉ được chấp nhận khi đồng thời: mã kỹ thuật nằm trong danh sách ứng viên (bước 2), phiên đủ dấu vết bắt buộc (bước 3), và dòng bằng chứng SLM dẫn ra ở bước 4 có thật trong log và đúng là dòng dấu vết. Không đạt một trong ba điều kiện thì trả lý do (kèm các dòng dấu vết đúng, nếu có) để SLM điều tra tiếp; hết 6 lượt vẫn không qua được thì ghi "chưa xác nhận" thay vì đoán.

### Bước [6]. Cảnh báo
Chỉ bật khi demo (`agent.py --canh-bao`), chạy sau khi đã có kết luận: SLM được gọi thêm một lần để viết giải thích và đề xuất ứng phó, chỉ từ các dòng bằng chứng đã qua kiểm chứng ở bước 5. Không đổi kết luận, không bật khi đo chính thức.

## 3. Hướng đã thử và bỏ: tầng rộng (144 kỹ thuật)

Ở bản thiết kế tuần 2, nhóm dự tính hai tầng: tầng rộng nhận diện (không kiểm chứng) 144 kỹ thuật Windows có log Sysmon/PowerShell trong Splunk Attack Data (79 kỹ thuật ≥3 file: chính thức; 29 kỹ thuật 2 file: sơ bộ; 33 kỹ thuật 1 file + 3 kỹ thuật 0 file: chưa đo được), bên cạnh tầng sâu 8 kỹ thuật có kiểm chứng dấu vết đầy đủ.

Sau nhận xét của thầy qua GitHub sau tuần 4, nhóm bỏ tầng rộng, chỉ giữ 8 kỹ thuật (mục 2): tập trung vào câu hỏi cốt lõi — SLM có phát hiện tốt hơn luật + dấu vết không; giữ 8 kỹ thuật, không mở rộng. Từ tuần 4, toàn bộ công sức dồn vào làm sâu và kiểm chứng kỹ 8 kỹ thuật.

##  4. Fine-tune SLM (D1)
Dữ liệu fine-tune sinh từ log huấn luyện (data/nhan-file.csv, Splunk Attack Data), không dùng bộ phát triển, bộ thử hay log T1 (src/sinh_du_lieu_finetune.py). Với mỗi file có nhãn, chạy lại bước [1]-[3] để có đúng danh sách ứng viên và dòng log như khi agent chạy thật; đầu vào là prompt của bước kết luận, đáp án là JSON gồm mã kỹ thuật và số dòng bằng chứng. Được 60 mẫu tấn công phủ 8 kỹ thuật (T1059.001 24, T1021.001 7, T1053.005 7, T1547.001 7, T1105 6, T1003.001 5, T1070.001 3, T1136.001 1).

Không có mẫu BINH_THUONG: bản đầu gán BINH_THUONG cho phiên đủ dấu vết nhưng không khớp chuỗi tấn công đã biết, kiểm tra lại thấy lẫn phiên tấn công thật (mimikatz đọc lsass, cài Invoke-AtomicRedTeam) và rất nhiều lệnh -EncodedCommand, nên bỏ; log bình thường của nhóm gần như không có phiên đủ dấu vết (log Dũng: 1/353 phiên) nên không lấy thêm được.

Huấn luyện D1 ban đầu (đã bàn giao): QLoRA 4-bit trên Phi-4-mini-instruct, Google Colab GPU Tesla T4 15 GB; LoRA r = 16, alpha = 32 trên các lớp qkv_proj, o_proj, gate_up_proj, down_proj; 3 epoch, learning rate 2e-4; loss theo từng epoch 0,342 → 0,029 → 0,009; thời gian khoảng 45 phút; VRAM allocated đỉnh 8,74 GB. Đây là số liệu của lần chạy ban đầu, không phải lần chạy sửa. Prompt dài nhất của bộ dữ liệu có 6.632 token. Adapter D1 ban đầu được dùng cho bước merge và lượng tử hóa GGUF Q4_K_M để so sánh với mô hình gốc trên cùng bộ phát triển và cùng prompt.

**Lần chạy D1 sửa giảm VRAM — đã chạy và xác minh hoàn tất:** dùng cùng Phi-4-mini-instruct, QLoRA 4-bit NF4, attention SDPA và chỉ chiếu `lm_head` tại các vị trí dự đoán token đáp án; dataset 60 mẫu, 3 epoch, learning rate `2e-4`, gradient accumulation 4. Chạy trên Tesla T4 (VRAM tổng 14,56 GB). Loss trung bình theo epoch: `0,323625 → 0,030656 → 0,007841`; thời gian `1.532,10 giây` (khoảng 25 phút 32 giây); VRAM allocated đỉnh `8,41 GB`, reserved đỉnh `9,73 GB`. Mẫu dài nhất 6.632 token, thử forward + backward thành công với VRAM allocated đỉnh `8,15 GB`. Đối chiếu phép tính loss tùy chỉnh với loss Hugging Face trên mẫu ngắn nhất cho kết quả bằng nhau (`0,985877` và `0,985877`, độ lệch `0`, đạt ngưỡng dưới `0,01`). Nhật ký `d1-nhat-ky-sua-thieu-vram.json` ghi `status=COMPLETED`; adapter được lưu riêng tại `phi4mini-lora-tuan8-sdpa-answer-only` và đóng gói cùng nhật ký thành `D1_sua_VRAM_adapter_va_nhat_ky.zip` (84,39 MB). Lần chạy sửa có adapter riêng, không ghi đè adapter D1 ban đầu.
Fine-tune theo cách hỏi một lần (prompt kết luận của slm.py, SLM_PROMPT_MOI=1), nên D2 so trước/sau ở chế độ hỏi một lần; dùng mô hình fine-tune trong vòng lặp điều tra (mục 2, bước [4]) là khác định dạng lúc huấn luyện.

## 5. Cách đo kết quả

Tính theo phiên (`src/danh_gia.py`):

| Chỉ số | Định nghĩa |
|---|---|
| TP | Phiên tấn công được KẾT LUẬN đúng mã |
| FN | Phiên tấn công còn lại (dừng ở bước [2], chưa xác nhận, SLM lỗi, hoặc kết luận sai mã) |
| FP | Phiên log bình thường bị KẾT LUẬN, cộng phiên tấn công bị KẾT LUẬN sai mã |
| Precision, Recall, F1 | TP/(TP+FP), TP/(TP+FN), trung bình điều hòa |
| Tỷ lệ báo nhầm | Số phiên log bình thường bị KẾT LUẬN / số phiên log bình thường |
| Thời gian | Giây trung bình mỗi phiên (mọi phiên, và riêng phiên có hỏi SLM, kèm số lượt), mỗi file |
| Độ sớm | Số sự kiện từ đầu phiên đến khi đủ điều kiện kết luận đúng (không đo ở chế độ vòng lặp điều tra — chạy lại cả vòng lặp mỗi sự kiện quá chậm trên CPU) |

Phiên "còn lại" trong file tấn công (không gán nhãn) không tính vào chỉ số.

Bộ phát triển (21 phiên tấn công Atomic Red Team đã lọc tiền tố, log Dũng, log Thiên tuần 1) dùng để chỉnh trong lúc phát triển. Bộ thử (`data/bo-thu.csv`) chỉ đo một lần ở lần đo cuối, cùng log máy lạ chưa từng dùng để chỉnh — đây là số liệu chính thức để báo cáo hiệu năng.

Bốn cách so sánh trên cùng phiên: Sigma (quy tắc, không học), luật + dấu vết (không SLM, bước [2][3][5]), vòng lặp với SLM gốc (bước [2]-[5], phi4-mini chưa fine-tune), vòng lặp/SLM sau fine-tune (D1/D2).

## 6. Cách so sánh với công cụ dựa luật (Sigma/Hayabusa)

Để có đối chứng, nhóm chạy công cụ phát hiện dựa luật Sigma (qua Hayabusa) trên cùng dữ liệu đã dùng cho agent (bộ phát triển + log bình thường), xem chi tiết `docs/ket-qua/tuan8-cau-hinh-sigma.md` và `docs/ket-qua/tuan8-ket-qua-sigma.md`.

Điểm mấu chốt của cách ghép: khớp cảnh báo Sigma với phiên của agent theo (tên file, Event ID, UtcTime gốc từ EventData) — không dùng RecordID (hai hệ thống đọc từ hai trường khác nhau trong EVTX nên không tương thích) và không dùng cột Timestamp mặc định của Hayabusa (đó là TimeCreated, lệch so với UtcTime thật). Một phiên tính là phát hiện đúng (TP) khi Sigma có cảnh báo đúng mã kỹ thuật (so khớp chính xác qua MitreTags), không chỉ "có cảnh báo bất kỳ".

**Lưu ý về tính công bằng:** log Dũng và log Thiên tuần 1 dùng trong lần so sánh này đã được dùng để chỉnh sửa agent lúc phát triển, nên trên 2 log này agent có lợi thế hơn Sigma khi so tỉ lệ báo nhầm — đây chưa phải so sánh công bằng tuyệt đối giữa 2 phương pháp. So sánh công bằng thực sự sẽ là lần đo cuối trên bộ thử cố định + log máy hoàn toàn lạ; script `src/bang_phien.py` và `src/doi_chieu_sigma.py` giữ nguyên để chạy lại khi đó.

## 7. Hạn chế của phương pháp
- Ngưỡng 300 giây để tách phiên và ngưỡng 0,5 để qua bước so khớp đều chọn từ tuần 2, chưa thử nghiệm có hệ thống các giá trị khác.
- Luật Startup mặc định TẮT (mục 2, bước [2]) — nếu bật, mức tăng phát hiện đo được trên bộ thử không phải kiểm định độc lập vì luật được thiết kế sau khi đã xem bộ thử.
- Ký hiệu SUA_REGISTRY (bước [2]) không phân biệt ghi/xóa giá trị registry. Sau bản sửa K5 (tuần 8), bước kiểm chứng (bước [5]) đã chặn được trường hợp xóa giá trị khóa Run (reg delete không còn bị kết luận, đã thử trên máy thật). Hạn chế còn lại: bước so khớp (bước [2]) vẫn chấm phiên reg delete tới 0,968 điểm cho T1547.001 vì ký hiệu không phân biệt ghi/xóa — muốn sửa dứt điểm phải đổi ký hiệu và train lại mẫu chuỗi.
- Vòng lặp điều tra với phi4-mini gốc (chưa fine-tune) trên bộ phát triển chưa tốt hơn luật + dấu vết không SLM (F1 0,537 so với 0,558; docs/ket-qua/tuan8-k2-vong-lap.md). phi4-mini còn phí lượt (gọi lặp một hành động một lần rồi mới bị khóa); mỗi phiên hiện chỉ kết luận một kỹ thuật dù phiên có thể chứa nhiều kỹ thuật nối tiếp; câu giải thích cảnh báo (bước [6]) do SLM viết đôi khi còn sai chi tiết nhỏ. Fine-tune (mục 4) chỉ nhắm bước kết luận (chọn mã, dòng bằng chứng), không sửa được việc phí lượt hay một kỹ thuật/phiên. Kết quả D2 cho thấy fine-tune cải thiện F1 ở chế độ hỏi một lần từ 0,080 lên 0,571; trong vòng lặp, F1 là 0,585 so với 0,537 của mô hình gốc và 0,558 của luật + dấu vết không SLM. Tuy nhiên, mô hình fine-tune vẫn có xu hướng chọn kỹ thuật cả trên phiên bình thường do dữ liệu huấn luyện không có mẫu BINH_THUONG; xem phân tích tại docs/ket-qua/tuan8-phan-tich-loi-slm.md và số liệu tại docs/ket-qua/tuan8-d2-fine-tune.md.
- Hướng tầng rộng (144 kỹ thuật, mục 3) đã bỏ từ tuần 4 nên đồ án chỉ báo cáo hiệu năng chắc chắn cho 8 kỹ thuật tầng sâu, không bao quát các kỹ thuật Windows khác.
