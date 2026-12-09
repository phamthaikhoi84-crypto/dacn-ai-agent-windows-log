# Tuần 8 — D3: Phân tích lỗi SLM và kết quả fine-tune


## 1. Phạm vi và dữ liệu

D3 tổng hợp kết quả fine-tune D1 và đánh giá trước/sau fine-tune D2. D1, D2, D3 là mã công việc của tuần 8, không phải tên phiên bản mô hình.

D2 được đo ngày 03/12/2026 trên laptop Khôi (CPU, Ollama), dùng cùng bộ dữ liệu với K2 và Sigma:
- `data/bo-phat-trien-so-sanh-v1-v2.csv`
- 21 phiên tấn công, log Dũng có 2.573 phiên và log Thiên tuần 1 có 526 phiên.
- Ngưỡng 0,5; luật Startup tắt.
- Hai mô hình dùng lượng tử Q4_K_M. Mô hình fine-tune là Phi-4-mini sau khi gộp adapter LoRA của lần D1 ban đầu và chuyển GGUF (`phi4mini-tuan8`); D2, đo cuối và K6 đều đo mô hình này, không đo adapter của lần chạy sửa VRAM (mục 2).
- Dữ liệu D1 gồm 60 mẫu tấn công, 8 kỹ thuật; huấn luyện 3 epoch.

## 2. Kết quả D1 — huấn luyện LoRA

**Lần D1 ban đầu (đã bàn giao):**
- Nền: Phi-4-mini-instruct; QLoRA 4-bit trên Google Colab, GPU Tesla T4 15 GB.
- LoRA: `r=16`, `alpha=32`; các lớp `qkv_proj`, `o_proj`, `gate_up_proj`, `down_proj`.
- Số epoch: 3; learning rate: `2e-4`.
- Loss theo từng epoch: `0,342 → 0,029 → 0,009`.
- Thời gian huấn luyện: khoảng 45 phút; VRAM allocated đỉnh: 8,74 GB.
- Prompt dài nhất: 6.632 token.

**Lần D1 sửa giảm VRAM (đã chạy và xác minh):** Phi-4-mini-instruct, QLoRA 4-bit NF4, attention SDPA và chỉ chiếu `lm_head` tại vị trí dự đoán token đáp án; 60 mẫu, 3 epoch, learning rate `2e-4`, gradient accumulation 4; chạy trên Tesla T4 với VRAM tổng 14,56 GB.

| Chỉ số lần chạy sửa | Kết quả |
|---|---:|
| Loss trung bình epoch 1 | 0,323625 |
| Loss trung bình epoch 2 | 0,030656 |
| Loss trung bình epoch 3 | 0,007841 |
| Thời gian huấn luyện | 1.532,10 giây (~25 phút 32 giây) |
| VRAM allocated đỉnh | 8,41 GB |
| VRAM reserved đỉnh | 9,73 GB |
| Token mẫu dài nhất | 6.632 |
| VRAM allocated đỉnh khi thử forward + backward mẫu dài nhất | 8,15 GB |

**Kiểm chứng phép tính loss:** trên mẫu ngắn nhất (chỉ số 8), loss tự tính và loss Hugging Face đều bằng `0,985877`; độ lệch tuyệt đối `0,000000`, đạt điều kiện nhỏ hơn `0,01`. Thử forward + backward trên mẫu dài nhất 6.632 token hoàn tất.

**Xác minh lưu kết quả:** file nhật ký `d1-nhat-ky-sua-thieu-vram.json` tồn tại và ghi `status=COMPLETED`, 60 mẫu, 3 epoch; thư mục adapter riêng `phi4mini-lora-tuan8-sdpa-answer-only` tồn tại, có `adapter_model.safetensors` (92.309.112 byte), cấu hình và tokenizer. Adapter cùng nhật ký đã được đóng gói thành `D1_sua_VRAM_adapter_va_nhat_ky.zip` (84,39 MB).

Loss huấn luyện giảm mạnh qua ba epoch cho thấy mô hình khớp tốt với 60 mẫu huấn luyện. Tuy nhiên, loss huấn luyện thấp không tự chứng minh khả năng tổng quát hóa; bộ dữ liệu nhỏ, chỉ gồm mẫu tấn công và chưa có tập validation độc lập là hạn chế cần nêu rõ. Hai lần chạy D1 có adapter và số liệu riêng; không thay thế hoặc gộp kết quả lần ban đầu với lần sửa.
## 3. Kết quả D2 — trước và sau fine-tune

| Cách chạy | Đúng phiên tấn công | Sai mã | Báo nhầm trên log thường | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| Hỏi một lần, Phi-4-mini gốc | 1/21 | 0 | 3/3.099 (0,10%) | 0,250 | 0,048 | 0,080 |
| Hỏi một lần, fine-tune | 12/21 | 0 | 9/3.099 (0,29%) | 0,571 | 0,571 | 0,571 |
| Vòng lặp, Phi-4-mini gốc | 11/21 | 0 | 9/3.099 (0,29%) | 0,550 | 0,524 | 0,537 |
| Vòng lặp, fine-tune | 12/21 | 0 | 8/3.099 (0,26%) | 0,600 | 0,571 | 0,585 |
| Không SLM (luật + dấu vết) | 12/21 | 0 | 10/3.099 (0,32%) | 0,545 | 0,571 | 0,558 |
| Sigma (Hayabusa) | 15/21 | 2 | 155/3.099 (5,00%) | 0,087 | 0,714 | 0,155 |

Các chỉ số Precision, Recall, F1 được tính trên toàn bộ file đo, gồm cả log bình thường đã được dùng trong quá trình chỉnh agent; do đó kết quả có thể có lợi cho agent và không phải phép đo độc lập hoàn toàn. SLM không phát sinh lỗi ở cả ba lần đo được nêu trong báo cáo D2.

### 3.1. Phi-4-mini gốc hỏi một lần thường không kết luận

Trong 12 phiên tấn công có gọi SLM, 11 phiên trả `CHUA_XAC_NHAN`; chỉ phiên `T1547.001-1` được kết luận. Kết quả Recall chỉ đạt 0,048.

Điều có thể kết luận từ dữ liệu là mô hình gốc quá dè dặt với prompt kết luận hiện tại: phần lớn phiên có gọi SLM không đi tới kết luận. Báo cáo đo D2 không cung cấp phân tích định lượng đủ để quy nguyên nhân cho riêng một yếu tố như mẫu chat, cách diễn đạt prompt hay khả năng suy luận. Vì vậy không nên khẳng định một nguyên nhân duy nhất. Một khác biệt đã được ghi nhận là mẫu chat Ollama không thêm `<|end|>` sau lời nhắc hệ thống, khác mẫu chat Hugging Face lúc huấn luyện; tuy nhiên cả hai mô hình trong phép so sánh D2 đều dùng cùng mẫu Ollama.

### 3.2. Fine-tune tăng khả năng chọn ứng viên nhưng chưa học lớp bình thường

Ở chế độ hỏi một lần, fine-tune tăng số phiên tấn công kết luận đúng từ 1/21 lên 12/21, Recall từ 0,048 lên 0,571 và F1 từ 0,080 lên 0,571.

Tuy nhiên, mô hình fine-tune trùng hành vi với cấu hình không SLM ở 3.151/3.152 phiên (hỏi một lần) và 3.150/3.152 phiên (vòng lặp). Tất cả phiên tấn công mà fine-tune bắt được đều là các phiên luật + dấu vết đã bắt được. Trên 10 lần hỏi SLM ở log bình thường, bản fine-tune hỏi một lần đều chọn một mã kỹ thuật, không lần nào chọn `BINH_THUONG`.

Kết quả này phù hợp với cấu trúc dữ liệu huấn luyện: 60 mẫu đều là mẫu tấn công, không có mẫu `BINH_THUONG`. Do đó mô hình được tối ưu để chọn mã kỹ thuật và dòng bằng chứng từ ứng viên, nhưng không được dạy đủ ví dụ để học ranh giới giữa hoạt động tấn công và hoạt động bình thường. Đây là hạn chế dữ liệu huấn luyện, không nên diễn giải thành mô hình đã học khả năng phân biệt bình thường.

### 3.3. Vì sao báo nhầm giảm không đồng nghĩa mô hình nhận ra bình thường

Trên log bình thường, số báo nhầm giảm từ 10 (không SLM) xuống 9 (hỏi một lần fine-tune) và 8 (vòng lặp fine-tune). Nhưng log D2 chỉ ra rằng SLM không chọn `BINH_THUONG` trong 10 lần hỏi ở log thường. Một số trường hợp bị chặn ở bước kiểm chứng hoặc do hết lượt điều tra:
- Dũng #1656: luật báo nhầm T1547.001; fine-tune chọn T1059.001 nhưng không qua kiểm chứng, nên `CHUA_XAC_NHAN`.
- Dũng #2440: luật báo nhầm T1547.001; vòng lặp fine-tune hết lượt và để `CHUA_XAC_NHAN`.

Vì vậy, phần giảm báo nhầm chủ yếu đến từ cơ chế kiểm chứng và giới hạn lượt, không phải bằng chứng cho thấy SLM đã học nhận diện hoạt động bình thường.

### 3.4. Phân tích lỗi qua từng lượt điều tra

Kết quả đo cuối ngày 03/12/2026 trên bộ thử cố định cho thấy bản fine-tune có 14 phiên khác biệt so với cấu hình không SLM: 13 phiên bình thường và 1 phiên tấn công. Trong các phiên này, mô hình có xu hướng giữ ứng viên thiếu dấu vết bắt buộc; bộ kiểm chứng từ chối kết luận nhưng mô hình vẫn lặp lại lựa chọn cho đến khi hết giới hạn lượt.

Trong 14 phiên:
- 8 phiên trên máy Khôi là hoạt động bình thường: phần mềm Lenovo tạo scheduled task `LvfDriverRemoval` và `LvfGuiRemoval`. Fine-tune chọn `T1070.001` ở các phiên này dù không có dấu vết bắt buộc của kỹ thuật đó.
- 5 phiên: fine-tune chọn `T1003.001` dù dấu vết phù hợp với `T1547.001` hoặc `T1059.001`.
- 1 phiên tấn công `babyshark_mimikatz_powershell #4`: fine-tune chọn `T1053.005` dù dấu vết thuộc `T1003.001`, làm mất một phát hiện đúng.

**Thống kê số lần sử dụng công cụ trên 35 phiên:**

| Công cụ | Gốc: số lượt gọi | Fine-tune: số lượt gọi | Gốc: số phiên | Fine-tune: số phiên |
|---|---:|---:|---:|---:|
| `tra_event_id` | 31 | 71 | 17/35 | 35/35 |
| `tra_mitre` | 4 | 62 | 3/35 | 32/35 |
| `lay_log_quanh` | 35 | 4 | 20/35 | 2/35 |
| `kiem_dau_vet` | 42 | 3 | 26/35 | 2/35 |
| `ket_luan` | 52 | 59 | 35/35 | 35/35 |

**Các chuỗi hành động tiêu biểu:**

| Chuỗi hành động | Mô hình gốc | Fine-tune |
|---|---:|---:|
| `kiem_dau_vet → kiem_dau_vet → lay_log_quanh → lay_log_quanh` | 5 phiên | 0 phiên |
| `tra_event_id → tra_event_id → tra_mitre → tra_mitre` | 0 phiên | 29 phiên |
| `tra_event_id → tra_event_id → lay_log_quanh → lay_log_quanh` | 2 phiên | 2 phiên |
| `tra_event_id → tra_event_id → kiem_dau_vet → kiem_dau_vet` | 1 phiên | 1 phiên |

Trong 29 phiên fine-tune có chuỗi tra Event ID hai lần rồi tra MITRE hai lần, 20 phiên tiếp tục gọi `ket_luan` hai lần và 9 phiên gọi một lần. Ngoài các chuỗi tiêu biểu trên, các phiên còn có những trình tự khác.

**Phân tích 8 phiên chọn sai `T1070.001` trên máy Khôi:**

Cả 8 phiên đều là hoạt động bình thường do phần mềm Lenovo tạo các scheduled task `LvfDriverRemoval` và `LvfGuiRemoval`. Lệnh `schtasks.exe /Create` có xuất hiện nên dấu vết của ứng viên `T1053.005` được ghi nhận, nhưng riêng dấu vết này không đủ để kết luận có tấn công. Dấu vết bắt buộc của `T1070.001` như `wevtutil cl` hoặc `Clear-EventLog` không xuất hiện.

Trong các phiên này, lượt tra MITRE thứ 3 đã thể hiện việc fine-tune chọn `T1070.001`. Mô hình tiếp tục tra cứu cùng kỹ thuật và gọi `ket_luan` với mã đó ở các lượt sau. Bộ kiểm chứng từ chối kết luận vì thiếu dấu vết bắt buộc, nhưng mô hình không chuyển sang ứng viên khác. Mô hình gốc chọn ứng viên có dấu vết `T1053.005` ở 7/8 phiên; do cả 8 phiên thực tế đều là hoạt động bình thường, 7 kết luận này là báo nhầm. Ở phiên còn lại, mô hình gốc cũng chọn `T1070.001` nhưng không xác nhận được. Fine-tune tránh được các kết luận báo nhầm này vì lựa chọn `T1070.001` không vượt qua kiểm chứng, chứ không phải vì mô hình đã nhận diện đúng hoạt động bình thường.

Đáng chú ý, Event ID 10 được tra cứu trong 69/71 lần gọi `tra_event_id` của fine-tune. Event ID 10 liên quan đến hoạt động truy cập tiến trình, không tự nó chứng minh hành vi xóa nhật ký. Vì vậy, việc tra Event ID 10 không phải bằng chứng đủ để kết luận `T1070.001`.

**Trả lời các câu hỏi điều tra:**

(a) Trong 8 phiên bình thường trên máy Khôi, fine-tune chọn `T1070.001` từ lượt tra MITRE thứ 3; các kết luận thử ở những lượt `ket_luan` tiếp theo đều bị bộ kiểm chứng từ chối do thiếu dấu vết bắt buộc.

(b) Hành vi này phù hợp với giả thuyết fine-tune bằng dữ liệu hỏi một lần làm mô hình thiên về chọn mã/kết luận thay vì sử dụng công cụ kiểm chứng. Tuy nhiên, log hiện tại chỉ chứng minh sự thay đổi hành vi sử dụng công cụ, chưa chứng minh quan hệ nhân quả. Cần thí nghiệm đối chứng với dữ liệu huấn luyện có và không có mẫu sử dụng công cụ để xác nhận.

(c) Trong 8 phiên bình thường trên máy Khôi, fine-tune ưu tiên `T1070.001` dù thiếu dấu vết bắt buộc, sau khi tra Event ID 10 rồi tra MITRE. Đây là hành vi chọn ứng viên không phù hợp với bằng chứng; không thể kết luận Event ID 10 là nguyên nhân trực tiếp khiến mô hình chọn kỹ thuật này.

**Nhận định:** Fine-tune đã thay đổi chiến lược điều tra theo hướng tăng tra cứu lặp lại và giảm kiểm chứng bằng `kiem_dau_vet`, `lay_log_quanh`. Bộ kiểm chứng vẫn ngăn được việc xác nhận kết luận thiếu bằng chứng, nhưng chưa khiến mô hình đổi ứng viên. Đây là hạn chế trong lựa chọn và điều chỉnh ứng viên qua nhiều lượt.

## 4. Đánh giá chung

1. Trên 21 phiên tấn công của bộ phát triển, fine-tune cải thiện khả năng kết luận đúng khi hỏi một lần, từ 1 lên 12 phiên. Kết quả này không đảm bảo khả năng tổng quát hóa trên bộ thử.
2. Trên bộ thử cố định gồm 29 phiên tấn công và 3.290 phiên bình thường:

| Cấu hình | Phát hiện tấn công | Báo nhầm | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| Không SLM | 7/29 | 18/3.290 (0,55%) | 0,280 | 0,241 | 0,259 |
| Mô hình gốc, vòng lặp | 7/29 | 16/3.290 (0,49%) | 0,304 | 0,241 | 0,269 |
| Fine-tune, vòng lặp | 6/29 | 5/3.290 (0,15%) | 0,545 | 0,207 | 0,300 |
| Sigma (Hayabusa) | 15/29 | 149/3.290 (4,53%) | 0,091 | 0,517 | 0,155 |

Fine-tune giảm báo nhầm nhưng cũng giảm số phiên tấn công phát hiện đúng. F1 tăng không đồng nghĩa khả năng phát hiện tấn công được cải thiện toàn diện. Dòng Sigma sử dụng số liệu Khôi bàn giao sau khi tách đúng cùng phạm vi 29 phiên tấn công và 3.290 phiên bình thường; không dùng số liệu Sigma trên toàn bộ file thay thế cho dòng này.

3. Kết quả Sigma trong phép đánh giá trên bộ phát triển là 15/21 phiên tấn công, Recall 0,714; báo nhầm 155/3.099 phiên bình thường (5,00%) và có 2 phiên sai mã. Đây là kết quả trên bộ phát triển, không gộp với bộ thử cố định ở bảng trên.
4. Trên máy lạ thứ hai (K6, laptop của một người quen ngoài nhóm), kết quả báo nhầm được đo riêng trên 1.332 phiên bình thường: không SLM 5 phiên, mô hình gốc 3 phiên, fine-tune 2 phiên. Không cộng K6 vào bộ thử chính.
5. Loss huấn luyện 0,009 không chứng minh mô hình tổng quát hóa tốt. Bộ huấn luyện có 60 mẫu tấn công, chưa có tập validation độc lập và chưa có mẫu bình thường.
6. Phân tích từng lượt cho thấy fine-tune tăng tra cứu nhưng giảm kiểm chứng bằng công cụ. Mô hình có thể lặp lại ứng viên sai dù bộ kiểm chứng đã từ chối.
7. **So sánh Sigma trên phạm vi mọi file:** Sigma phát hiện 16/32 phiên tấn công, có 2 phiên sai mã và báo nhầm 276/5.863 phiên bình thường (4,71%); Precision 0,054, Recall 0,500, F1 0,098. Đây là phép đo bổ sung trên toàn bộ file, bao gồm cả các file đã dùng để chỉnh agent. Khi đối chiếu trực tiếp với agent trên cùng phạm vi này, xem bảng trong `docs/ket-qua/tuan8-do-cuoi.md`.

## 5. Hướng khắc phục

- Thu thập phiên bình thường thực tế có đủ sự kiện/dấu vết tương tự các kỹ thuật, kiểm tra nhãn thủ công trước khi đưa vào huấn luyện.
- Bổ sung mẫu `BINH_THUONG` đa dạng, tránh gán nhãn bình thường chỉ vì chuỗi không khớp mẫu tấn công.
- Tách train/validation/test theo file log hoặc máy, tránh để các phiên gần giống nhau xuất hiện ở cả train và test.
- Giữ nguyên cùng prompt, mẫu chat, lượng tử và điều kiện chạy khi so sánh trước/sau fine-tune.
- Báo cáo riêng kết quả hỏi một lần và vòng lặp; không gộp hai chế độ vì định dạng đầu vào và mục tiêu sử dụng khác nhau.

## 6. Nguồn kết quả

- D1 ban đầu và lần chạy sửa giảm VRAM: mục 2 của báo cáo này; nhật ký xác minh lần chạy sửa là `d1-nhat-ky-sua-thieu-vram.json`, adapter được đóng gói trong `D1_sua_VRAM_adapter_va_nhat_ky.zip`.
- D2: `docs/ket-qua/tuan8-d2-fine-tune.md`.
- K2: `docs/ket-qua/tuan8-k2-vong-lap.md`.
- Phương pháp: `docs/bao-cao/chuong-2-co-so-ly-thuyet.md`, mục 2.5.5 (bản nháp cũ: `docs/luu-tru/phuong-phap-nhap-tuan8.md`, mục 4).
- Bộ thử cuối: `docs/ket-qua/tuan8-do-cuoi.md`.
- K6: `docs/ket-qua/tuan8-k6-may-la-thu-hai.md`.
- Phân tích từng lượt: dữ liệu trong `d3-dieu-tra.zip` do Khôi bàn giao. Chỉ sử dụng số liệu phân tích; không đưa ZIP, EVTX hoặc log máy Khôi lên Git.

## 7. Bổ sung: đếm lỗi theo kỹ thuật và Event ID (Khôi, 5/12/2026)

Đếm từ `ket_qua_phien.csv` và chi tiết từng lượt của lần đo cuối (`output/do-cuoi-goc`, `output/do-cuoi-ft`) và K6
(`output/k6-goc`, `output/k6-ft`) trên máy Khôi, cấu hình khóa `khoa-do-cuoi-tuan8`. Chỉ tính log chưa dùng để chỉnh
agent: 4.622 phiên bình thường (Thiên tuần 3, Thiên tuần 4, máy Khôi, máy lạ thứ hai) và 29 phiên tấn công của bộ thử.

**Báo nhầm theo kỹ thuật** (phiên bình thường bị KẾT LUẬN). Event ID là loại sự kiện làm dấu vết bắt buộc trong
`src/dau_vet.py`.

| Kỹ thuật | Event ID của dấu vết | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Hoạt động hợp lệ gây ra (không SLM) |
|---|---|---|---|---|---|
| T1053.005 | 1 (`schtasks /create`) | 10 | 8 | 2 | Lenovo tạo task `LvfDriverRemoval` (máy Khôi 9), Thiên tuần 4 (1) |
| T1059.001 | 1 (dòng lệnh PowerShell) | 7 | 6 | 3 | PowerShell `-NoProfile` hỏi RAM, bản quyền (máy lạ thứ hai 5), PowerShell ẩn của VS Code (máy Khôi 2) |
| T1547.001 | 13 (ghi khóa Run) | 6 | 5 | 2 | Edge, UniKey ghi khóa Run (máy Khôi 4), Thiên tuần 4 (2) |
| **Tổng** | | **23** | **19** | **7** | |

Không có báo nhầm nào ở T1003.001 (Event 10), T1105, T1136.001, T1070.001, T1021.001.

**Kết luận của SLM bị bước kiểm chứng từ chối** (đếm theo lượt, một phiên có thể bị từ chối nhiều lượt):

| Lý do từ chối | Mã SLM chọn | Vòng lặp gốc | Vòng lặp fine-tune |
|---|---|---|---|
| Chọn ứng viên thiếu dấu vết bắt buộc | T1070.001 (cần Event 1 `wevtutil cl`) | 4 | 16 |
| | T1003.001 (cần Event 10 đọc lsass) | 2 | 14 |
| | T1053.005 | 2 | 4 |
| Đúng mã nhưng dẫn sai dòng bằng chứng | T1053.005, T1547.001, T1059.001 | 8 | 6 |
| Mã không nằm trong ứng viên | T1003.001 | 1 | 0 |
| **Tổng** | | **17** | **40** |

Đọc bảng:

- Báo nhầm tập trung ở 3 kỹ thuật có dấu vết là **Event 1 (tạo tiến trình) và Event 13 (ghi registry)**: phần mềm hợp lệ
  tạo đúng loại sự kiện mà kỹ thuật tấn công để lại. Dấu vết dựa trên Event 10 (đọc bộ nhớ lsass) không gây báo nhầm.
- Lỗi chính của SLM là **chọn ứng viên không có dấu vết**, nhất là T1070.001 và T1003.001: hai mã này có trong danh sách
  ứng viên ở bước 2 nhưng phiên không có Event 1 `wevtutil cl` hay Event 10 đọc lsass. Bản fine-tune mắc lỗi này
  34 lượt, bản gốc 8 lượt, khớp với việc bản fine-tune gần như không gọi `kiem_dau_vet` (mục 3.4).
- Bản gốc hay "đúng mã nhưng dẫn sai dòng" hơn (8 so với 6): biết kỹ thuật nhưng chỉ vào dòng log không phải dòng
  dấu vết; bước kiểm chứng chỉ ra dòng đúng để SLM sửa ở lượt sau (ví dụ kịch bản Dumpert trong `docs/demo.md`).
