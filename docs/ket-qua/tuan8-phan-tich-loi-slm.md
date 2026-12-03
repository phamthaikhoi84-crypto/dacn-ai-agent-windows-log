# Tuần 8 — D3: Phân tích lỗi SLM và kết quả fine-tune


## 1. Phạm vi và dữ liệu

D3 tổng hợp kết quả fine-tune D1 và đánh giá trước/sau fine-tune D2. D1, D2, D3 là mã công việc của tuần 8, không phải tên phiên bản mô hình.

D2 được đo ngày 03/12/2026 trên laptop Khôi (CPU, Ollama), dùng cùng bộ dữ liệu với K2 và Sigma:
- `data/bo-phat-trien-so-sanh-v1-v2.csv`
- 21 phiên tấn công, log Dũng có 2.573 phiên và log Thiên tuần 1 có 526 phiên.
- Ngưỡng 0,5; luật Startup tắt.
- Hai mô hình dùng lượng tử Q4_K_M. Mô hình fine-tune là Phi-4-mini sau khi gộp adapter LoRA D1 và chuyển GGUF.
- Dữ liệu D1 gồm 60 mẫu tấn công, 8 kỹ thuật; huấn luyện 3 epoch.

## 2. Kết quả D1 — huấn luyện LoRA

Cấu hình và số liệu được bàn giao:
- Nền: Phi-4-mini-instruct; QLoRA 4-bit trên Google Colab, GPU Tesla T4 15 GB.
- LoRA: `r=16`, `alpha=32`; các lớp `qkv_proj`, `o_proj`, `gate_up_proj`, `down_proj`.
- Số epoch: 3.
- Learning rate: `2e-4`.
- Loss theo từng epoch: `0,342 → 0,029 → 0,009`.
- Thời gian huấn luyện: 45 phút.
- VRAM đỉnh: 8,74 GB.
- Prompt dài nhất: 6.632 token.

Loss giảm mạnh qua ba epoch cho thấy mô hình khớp rất tốt với 60 mẫu huấn luyện. Tuy nhiên, loss huấn luyện thấp không tự chứng minh khả năng tổng quát hóa; bộ dữ liệu nhỏ và chưa có tập validation độc lập là hạn chế cần nêu rõ.

**Giới hạn xác minh triển khai:** hiện chưa có notebook/script huấn luyện gốc để kiểm tra trực tiếp cách tạo `labels` và tính `logits`. Vì vậy, báo cáo này chưa khẳng định loss chỉ tính trên token đáp án, cũng chưa khẳng định logits chỉ được tính tại vị trí đáp án. Hai kỹ thuật này là hai việc khác nhau: đặt nhãn prompt thành `-100` thường chỉ loại prompt khỏi loss, không đồng nghĩa mô hình chỉ tạo logits ở các vị trí đáp án.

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

### 3.4. Kết quả đo cuối trên bộ thử: fine-tune chọn ứng viên thiếu dấu vết

Kết quả đo cuối ngày 03/12/2026 trên bộ thử cố định cho thấy bản fine-tune có 14 phiên khác biệt so với bản không SLM: 13 phiên bình thường và 1 phiên tấn công. Cả 14 phiên đều gặp cùng một kiểu lỗi: SLM kết luận một ứng viên không có dấu vết bắt buộc; bước kiểm chứng từ chối kết luận; hai lượt điều tra cuối lặp lại kết luận đó cho đến khi hết giới hạn 6 lượt. Các phiên kết thúc ở trạng thái `CHUA_XAC_NHAN`.

Trong 14 phiên này:
- 8 phiên trên máy Khôi: SLM chọn `T1070.001` dù ứng viên có dấu vết là `T1053.005`.
- 5 phiên: SLM chọn `T1003.001` dù ứng viên có dấu vết là `T1547.001` hoặc `T1059.001`.
- 1 phiên tấn công `babyshark_mimikatz_powershell #4`: SLM chọn `T1053.005` dù dấu vết thuộc `T1003.001`, làm mất một phát hiện đúng.

Kết quả này cho thấy khả năng chọn ứng viên tốt trên bộ phát triển không đảm bảo khả năng tổng quát hóa trên bộ thử. Trên bộ phát triển, fine-tune trùng hành vi với bản không SLM ở 3.150/3.152 phiên; nhưng trên máy Khôi, mô hình chọn sai ứng viên ở 12/15 phiên có SLM.

**Nhận định:** vấn đề không chỉ nằm ở việc SLM chưa đủ bằng chứng để kết luận. Mô hình còn có xu hướng giữ một ứng viên sai và lặp lại lựa chọn đó qua nhiều lượt, dù bước kiểm chứng đã từ chối. Đây là hạn chế về lựa chọn và điều chỉnh ứng viên trong vòng lặp điều tra. Cần phân tích log từng lượt để xác định vì sao mô hình tiếp tục giữ ứng viên sai thay vì chuyển sang ứng viên có dấu vết.
## 4. Đánh giá chung

1. Fine-tune cải thiện rõ khả năng đưa ra kết luận đúng trên 21 phiên tấn công của bộ phát triển: hỏi một lần tăng từ 1 lên 12 phiên.
2. Trong vòng lặp, fine-tune đạt F1 0,585, cao hơn cấu hình không SLM 0,558 một mức nhỏ. Chênh lệch này chưa đủ để khẳng định SLM tốt hơn luật + dấu vết, nhất là vì log bình thường đã được dùng để chỉnh agent.
3. Sigma phát hiện 15/21 phiên tấn công (Recall 0,714) nhưng báo nhầm 155/3.099 phiên bình thường (5,00%) và có 2 phiên sai mã. Agent có tỷ lệ báo nhầm thấp hơn nhiều, nhưng bỏ sót nhiều phiên tấn công hơn.
4. Không thể dùng loss huấn luyện 0,009 làm bằng chứng mô hình tổng quát hóa tốt. Cần bổ sung dữ liệu bình thường đủ dấu vết và tập kiểm tra độc lập.
5. Cần đánh giá trên bộ thử cố định chưa dùng để chỉnh mô hình/agent trước khi đưa ra kết luận cuối cùng về hiệu năng.

## 5. Hướng khắc phục

- Thu thập phiên bình thường thực tế có đủ sự kiện/dấu vết tương tự các kỹ thuật, kiểm tra nhãn thủ công trước khi đưa vào huấn luyện.
- Bổ sung mẫu `BINH_THUONG` đa dạng, tránh gán nhãn bình thường chỉ vì chuỗi không khớp mẫu tấn công.
- Tách train/validation/test theo file log hoặc máy, tránh để các phiên gần giống nhau xuất hiện ở cả train và test.
- Giữ nguyên cùng prompt, mẫu chat, lượng tử và điều kiện chạy khi so sánh trước/sau fine-tune.
- Báo cáo riêng kết quả hỏi một lần và vòng lặp; không gộp hai chế độ vì định dạng đầu vào và mục tiêu sử dụng khác nhau.

## 6. Nguồn kết quả

- D1: số liệu huấn luyện được nhóm bàn giao (3 epoch, learning rate `2e-4`, loss `0,342 → 0,029 → 0,009`, 45 phút, VRAM đỉnh 8,74 GB).
- D2: `docs/ket-qua/tuan8-d2-fine-tune.md`.
- K2: `docs/ket-qua/tuan8-k2-vong-lap.md`.
- Phương pháp: `docs/bao-cao/phuong-phap.md`, mục 4.
