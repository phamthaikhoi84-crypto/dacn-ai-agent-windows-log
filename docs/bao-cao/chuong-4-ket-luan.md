# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu đề ra ở Chương 1 (mục 1.3.2):

1. **Tìm hiểu khung MITRE ATT&CK và các sự kiện log liên quan 8 kỹ thuật** —
   hoàn thành (Chương 2, mục 2.1–2.2).
2. **Xây dựng bộ dữ liệu log tấn công có nhãn và log bình thường** — hoàn
   thành (Chương 2, mục 2.6); bộ thử cố định đã khóa cấu hình và đo chính
   thức ở tuần 8.
3. **Tự viết agent bằng Python, không dùng framework dựng sẵn** — hoàn
   thành: toàn bộ 6 bước (Chương 2, mục 2.5) và các công cụ điều tra đều
   tự viết, gọi thẳng Ollama.
4. **Xây dựng bước kiểm chứng bắt buộc bằng dấu vết log** — hoàn thành
   (bước 5, Chương 2 mục 2.5.2): không có trường hợp kết luận sai mã kỹ thuật ở ba chế độ Agent
   đo trên bộ thử chính thức (mục 4.2 dưới đây).
5. **Nối các phát hiện rời rạc thành chuỗi tấn công** — đã xây dựng
   (`src/chuoi_tan_cong.py`) và thử nghiệm bước đầu trên một log tấn công
   nhiều giai đoạn; kết quả định lượng cụ thể trình bày ở Chương 3.
6. **So sánh bốn mô hình ngôn ngữ nhỏ thuộc bốn họ khác nhau và thực nghiệm fine-tune Phi-4-mini** —
   hoàn thành: tuần 6 đã so sánh đủ 4 mô hình (phi4-mini, qwen3, llama3.2,
   gemma3) trên bộ thử, không mô hình nào phát hiện nhiều hơn chế độ không
   dùng SLM (không SLM 7/29, phi4-mini 6/29, qwen3 7/29, llama3.2 6/29,
   gemma3 6/29). Phần so sánh trước/sau fine-tune thực hiện trên phi4-mini
   — mô hình được chọn để fine-tune (Chương 2, mục 2.4).

Như vậy, các mục tiêu 1–4 và 6 đã hoàn thành; mục tiêu 5 (nối chuỗi tấn công) đã được triển khai và thử nghiệm bước đầu. Kết quả định lượng được trình bày ở Chương 3.

## 4.2. Trả lời câu hỏi nghiên cứu cốt lõi

Câu hỏi cốt lõi của đồ án hình thành từ góp ý của giảng viên hướng dẫn qua
GitHub sau tuần 4 (nhóm bỏ hướng tầng rộng 144 kỹ thuật để tập trung làm
sâu 8 kỹ thuật, xem Chương 2 mục 2.5): **SLM có giúp agent phát hiện tốt
hơn so với chỉ dùng luật + dấu vết bắt buộc (không có SLM) hay không?**

Số liệu chính thức để trả lời câu hỏi này là kết quả đo cuối trên bộ thử
cố định, cấu hình đã khóa, đo đúng một lần ở tuần 8 (`docs/ket-qua/tuan8-do-cuoi.md`):

| Chế độ | Đúng/29 | Sai mã | Báo nhầm/3.290 | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Không SLM (luật + dấu vết) | 7 | 0 | 0,55% (18) | 0,280 | 0,241 | 0,259 |
| Vòng lặp, phi4-mini gốc | 7 | 0 | 0,49% (16) | 0,304 | 0,241 | 0,269 |
| Vòng lặp, fine-tune (D1) | 6 | 0 | 0,15% (5) | 0,545 | 0,207 | 0,300 |
| Sigma (Hayabusa) | 15 | 1 | 4,53% (149) | 0,091 | 0,517 | 0,155 |

Trả lời ngắn gọn: **không.** Cả SLM gốc lẫn SLM sau fine-tune đều phát hiện
đúng số phiên bằng hoặc ít hơn (7/29 và 6/29) so với chỉ dùng luật + dấu
vết (7/29) — fine-tune còn làm mất một phiên tấn công thật đã phát hiện
đúng trước đó (`babyshark_mimikatz_powershell`): SLM chọn ứng viên có điểm
so khớp cao nhất là T1053.005, nhưng ứng viên này **thiếu dấu vết bắt
buộc**; ứng viên đúng, **đủ dấu vết**, là T1003.001, lại không được SLM
chọn — bước kiểm chứng từ chối kết luận T1053.005 liên tục cho tới hết 6
lượt, phiên thành CHƯA XÁC NHẬN thay vì kết luận đúng. F1 có vẻ tăng dần
(0,259 → 0,269 → 0,300) nhưng **không phải vì SLM phát hiện thêm hay nhận
ra hoạt động bình thường** — toàn bộ chênh lệch đến từ báo nhầm giảm, và
báo nhầm giảm là do SLM chọn một ứng viên **thiếu dấu vết bắt buộc**, bị
bước kiểm chứng từ chối, lặp lại kết luận đó ở 2 lượt cuối rồi hết 6 lượt,
phiên thành "chưa xác nhận" thay vì "kết luận". Không có lần nào SLM tự
trả lời BÌNH_THƯỜNG.

Điểm mạnh duy nhất được xác nhận: bước kiểm chứng (bước 5) làm đúng việc
của nó — **không có trường hợp kết luận sai mã kỹ thuật ở ba chế độ Agent** trên bộ thử. Trên
log của một máy hoàn toàn chưa ai xem trước (máy lạ thứ hai,
`docs/ket-qua/tuan8-k6-may-la-thu-hai.md`, 1.332 phiên trong 8 ngày),
báo nhầm cũng giảm dần qua ba chế độ (5 → 3 → 2), nhưng bằng đúng cơ chế
trên, không phải SLM nhận ra bình thường — bằng chứng rõ nhất: ba phiên có
**cùng một lệnh PowerShell** làm bằng chứng nhưng SLM kết luận khác nhau
giữa các phiên.

So với Sigma/Hayabusa: Sigma phát hiện đúng nhiều phiên tấn công hơn (15/29 so với 7/29) nhưng báo nhầm nhiều hơn hẳn (149 phiên so với 18/16/5), nên F1 của
agent (0,259–0,300) vẫn cao hơn Sigma (0,155). Phần Sigma vượt trội nằm ở
hai kỹ thuật T1547.001 và T1105: agent bị chặn ngay ở bước so khớp chuỗi
(bước 2) vì mẫu chuỗi học được chưa khớp biến thể trong bộ thử, chưa kịp
tới bước kiểm dấu vết (dù agent đã có luật dấu vết cho cả hai kỹ thuật —
riêng T1547.001 được sửa lại ở K5) — đây là hạn chế của thiết kế "mẫu
chuỗi trước, dấu vết sau", không phải do thiếu dấu vết.

## 4.3. Hạn chế

- **Điểm nghẽn là bước so khớp chuỗi, không phải SLM:** trong 22 phiên bị
  bỏ sót trên bộ thử, 17 phiên dừng lại ngay ở bước 2 vì không ứng viên
  nào đạt ngưỡng điểm 0,5 — mất trắng toàn bộ phiên của ba kỹ thuật
  T1021.001, T1136.001, T1547.001 (và 3/4 phiên T1105). SLM chỉ được gọi
  sau bước 3 nên không cứu được phiên nào trong số này. Mẫu chuỗi học từ
  rất ít dữ liệu (ví dụ T1136.001 chỉ 3 chuỗi từ 1 file) nên biến thể mới
  trong bộ thử không khớp.
- **Dấu vết T1059.001 (PowerShell) quá rộng:** chỉ cần tham số
  `-NoProfile`/`-nop` là khớp dấu vết, dù dòng lệnh thật chỉ là truy vấn
  thông tin máy (bản quyền Windows, dung lượng RAM qua WMI/CIM) chứ không
  phải tấn công — đây là nguồn gây toàn bộ 5 phiên báo nhầm trên máy lạ
  thứ hai.
- **Bộ thử không hoàn toàn "chưa thấy":** đã được đo ở tuần 5–6 với cấu
  hình cũ, nên nhóm đã biết trước nhiều phiên bỏ sót/báo nhầm trước khi
  khóa cấu hình ở tuần 8; dữ liệu thật sự chưa ai xem trước khi đo chỉ có
  log máy lạ thứ hai.
- **Mẫu thử nhỏ:** chỉ 29 phiên tấn công từ 19 file kịch bản dựng sẵn, nên
  khoảng tin cậy 95% còn rộng (ví dụ recall 7/29 có khoảng tin cậy 12–42%),
  chênh lệch 1–2 phiên giữa các chế độ không có nhiều ý nghĩa thống kê.
- **Chi phí vận hành lớn so với mức cải thiện:** mỗi phiên cần hỏi SLM
  tốn 2–2,7 phút trên CPU, trong khi không dùng SLM chỉ mất 0,35 giây/phiên
  — mức cải thiện F1 (nếu có) chưa tương xứng với chi phí này.
- Ký hiệu hành vi (`SUA_REGISTRY`...) không phân biệt thao tác ghi/xóa;
  vẫn gây chấm điểm cao nhầm ở bước so khớp chuỗi cho thao tác xóa cùng
  loại.
- Vòng lặp điều tra còn phí lượt, mỗi phiên chỉ kết luận một kỹ thuật dù
  phiên có thể chứa nhiều kỹ thuật nối tiếp, và câu giải thích cảnh báo do
  SLM viết đôi khi còn sai chi tiết nhỏ.
- Dữ liệu fine-tune không có mẫu BÌNH_THƯỜNG nên mô hình vẫn có xu hướng
  chọn một kỹ thuật thay vì nhận ra hoạt động bình thường.
- Hai kỹ thuật T1070.001, T1136.001 có rất ít dữ liệu huấn luyện, số đo
  liên quan chưa đáng tin cậy.
- Event ID 4104 (PowerShell Script Block Logging) hiện chưa được dùng làm
  dấu vết bắt buộc cho kỹ thuật nào, dù có thể giúp thu hẹp dấu vết
  T1059.001 chính xác hơn.
- Đề tài chỉ dừng ở 8 kỹ thuật tầng sâu có dấu vết bắt buộc (hướng tầng
  rộng 144 kỹ thuật đã bỏ từ tuần 4), nên chưa bao quát các kỹ thuật
  Windows khác ngoài phạm vi.

## 4.4. Hướng phát triển

- Giảm phụ thuộc cứng vào ngưỡng điểm so khớp chuỗi ở bước 2: cho phép một
  phiên có điểm thấp nhưng đã đủ dấu vết bắt buộc vẫn được đi tiếp tới
  bước 3–4, thay vì bị loại hoàn toàn ngay ở bước 2 — nhắm đúng điểm nghẽn
  đã nêu ở mục 4.3 (17/22 phiên bỏ sót).
- Thu hẹp lại dấu vết T1059.001: không coi riêng `-NoProfile`/`-NonInteractive`
  là đủ, chỉ tính khi kèm theo mã hóa (`-enc`), tải mã (`DownloadString`,
  `Invoke-Expression`) hoặc `-ExecutionPolicy Bypass`.
- Dùng thêm Event ID 4104 (nội dung script PowerShell đầy đủ) làm một phần
  dấu vết của T1059.001, thay vì chỉ dựa vào tham số dòng lệnh ở Event ID 1.
- Đổi ký hiệu hành vi để phân biệt thao tác ghi/xóa registry, rồi train
  lại mẫu chuỗi.
- Thu thêm dữ liệu huấn luyện cho hai kỹ thuật T1070.001 và T1136.001.
- Bổ sung mẫu BÌNH_THƯỜNG vào dữ liệu fine-tune.
- Đưa điều kiện dấu vết vào ngay khuôn JSON của vòng lặp điều tra: trường
  mã kỹ thuật của hành động `ket_luan` chỉ cho chọn các ứng viên đã đủ dấu
  vết bắt buộc, thay vì để SLM chọn rồi mới bị bước 5 từ chối. Cách này nhắm
  vào lỗi chính của SLM nêu ở mục 4.2 (chọn ứng viên thiếu dấu vết, như
  phiên `babyshark_mimikatz_powershell` bị mất khi fine-tune) và giảm số
  lượt bị phí. Vì thay đổi hành vi của bước 4 nên cần đo lại trên bộ phát
  triển trước khi dùng, chưa đưa vào cấu hình đã khóa của đồ án.
- Giảm phí lượt của vòng lặp điều tra và cho phép một phiên kết luận nhiều
  kỹ thuật nối tiếp thay vì chỉ một.
- Fine-tune thêm các mô hình còn lại (qwen3, llama3.2, gemma3) để so sánh
  đầy đủ trước/sau fine-tune cho cả 4 họ mô hình, không chỉ riêng phi4-mini.
- Thu thêm log bình thường từ nhiều máy/người dùng khác nhau để lớp "bình
  thường" không phụ thuộc vào thói quen của một người.
- Nếu còn thời gian và nguồn lực, cân nhắc mở rộng phạm vi sang các kỹ
  thuật MITRE ATT&CK khác ngoài 8 kỹ thuật hiện tại.