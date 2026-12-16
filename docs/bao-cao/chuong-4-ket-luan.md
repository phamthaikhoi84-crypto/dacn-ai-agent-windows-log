# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu đề ra ở Chương 1 (mục 1.3.2), đề tài hoàn thành đầy đủ 5/6 mục tiêu: xác định sự kiện log của 8 kỹ thuật ATT&CK (Chương 2, mục 2.1–2.2); xây dựng bộ dữ liệu log có nhãn và log bình thường, đã khóa cấu hình và đo ở tuần 8 (Chương 2, mục 2.6); tự viết toàn bộ agent 6 bước bằng Python, gọi thẳng Ollama, không dùng framework dựng sẵn (Chương 2, mục 2.5); đảm bảo bước kiểm chứng bắt buộc bằng dấu vết log, với kết luận sai mã kỹ thuật = 0 ở mọi chế độ đo (mục 4.2); và so sánh đủ 4 mô hình nhỏ ở tuần 6, không mô hình nào phát hiện nhiều hơn chế độ không SLM (không SLM 7/29, phi4-mini 6/29, qwen3 7/29, llama3.2 6/29, gemma3 6/29), so sánh trước/sau fine-tune mới thực hiện trên phi4-mini. Mục tiêu còn lại — nối các phát hiện rời rạc thành chuỗi tấn công — mới ở mức thử nghiệm bước đầu (`src/chuoi_tan_cong.py`), kết quả định lượng ở Chương 3.

## 4.2. Trả lời câu hỏi nghiên cứu cốt lõi

Câu hỏi cốt lõi (hình thành từ góp ý của giảng viên hướng dẫn qua GitHub sau tuần 4, khi nhóm bỏ hướng tầng rộng 144 kỹ thuật để tập trung làm sâu 8 kỹ thuật — Chương 2, mục 2.5.6): **SLM có giúp agent phát hiện tốt hơn so với chỉ dùng luật + dấu vết bắt buộc hay không?**

Số liệu đo cuối tuần 8, cấu hình đã khóa (29 phiên tấn công, 3.290 phiên bình thường, `docs/ket-qua/tuan8-do-cuoi.md`): không SLM 7/29 đúng, báo nhầm 0,55% (18), F1 = 0,259; phi4-mini gốc 7/29, báo nhầm 0,49% (16), F1 = 0,269; fine-tune (D1) 6/29, báo nhầm 0,15% (5), F1 = 0,300; Sigma (Hayabusa) 15/29 nhưng báo nhầm 4,53% (149), F1 = 0,155. Sai mã kỹ thuật = 0 ở cả ba chế độ agent.

Trả lời: **không.** SLM (gốc lẫn fine-tune) phát hiện đúng số phiên bằng hoặc ít hơn luật + dấu vết. F1 tăng dần không phải vì SLM phát hiện thêm, mà vì SLM thường chọn ứng viên **thiếu dấu vết bắt buộc**, bị bước kiểm chứng từ chối liên tục, phiên thành "chưa xác nhận" thay vì "kết luận" — báo nhầm giảm theo đó. Cơ chế này cũng làm fine-tune mất một phiên tấn công thật từng phát hiện đúng (`babyshark_mimikatz_powershell`): SLM chọn ứng viên khớp chuỗi cao nhất nhưng thiếu dấu vết (T1053.005) thay vì ứng viên đúng, đủ dấu vết (T1003.001). Trên log máy lạ thứ hai (1.332 phiên, chưa ai xem trước), báo nhầm cũng giảm dần (5 → 3 → 2) bằng đúng cơ chế trên.

So với Sigma/Hayabusa: Sigma bắt nhiều kỹ thuật hơn (15/29 so với 7/29) nhưng báo nhầm nhiều hơn hẳn, nên F1 agent vẫn cao hơn. Sigma chỉ vượt trội ở T1547.001 và T1105, nơi agent bị chặn ngay ở bước so khớp chuỗi (mẫu chuỗi chưa khớp biến thể), chưa tới được bước kiểm dấu vết.

## 4.3. Hạn chế

- **Điểm nghẽn là bước so khớp chuỗi, không phải SLM:** 17/22 phiên bỏ sót dừng ngay ở bước 2 vì không ứng viên nào đạt ngưỡng 0,5 — mất trắng T1021.001, T1136.001, T1547.001 (và 3/4 phiên T1105), do mẫu chuỗi học từ rất ít dữ liệu (T1136.001 chỉ 3 chuỗi từ 1 file).
- **Dấu vết T1059.001 (PowerShell) quá rộng:** chỉ cần `-NoProfile`/`-nop` là khớp, dù dòng lệnh thật chỉ truy vấn thông tin máy — nguồn gây toàn bộ 5 phiên báo nhầm trên máy lạ thứ hai.
- **Mẫu thử nhỏ:** 29 phiên tấn công từ 19 file, khoảng tin cậy 95% còn rộng (recall 7/29: 12–42%), chênh lệch 1–2 phiên giữa các chế độ chưa có nhiều ý nghĩa thống kê.
- **Chi phí lớn so với mức cải thiện:** mỗi phiên hỏi SLM tốn 2–2,7 phút trên CPU so với 0,35 giây/phiên khi không dùng SLM.

## 4.4. Hướng phát triển

- Giảm phụ thuộc cứng vào ngưỡng điểm ở bước 2: cho phép phiên điểm thấp nhưng đủ dấu vết vẫn đi tiếp tới bước 3–4, nhắm đúng điểm nghẽn ở mục 4.3.
- Thu hẹp dấu vết T1059.001 (chỉ tính khi kèm mã hóa, tải mã hoặc bypass chính sách) và dùng thêm Event ID 4104 làm một phần dấu vết.
- Đưa điều kiện dấu vết vào ngay khuôn JSON của bước 4 (`ket_luan` chỉ cho chọn ứng viên đã đủ dấu vết), nhắm vào lỗi chính ở mục 4.2; cần đo lại trên bộ phát triển trước khi dùng.
- Thu thêm dữ liệu huấn luyện cho T1070.001, T1136.001 và mẫu BÌNH_THƯỜNG; fine-tune nốt 3 mô hình còn lại; nếu còn thời gian, mở rộng sang các kỹ thuật ATT&CK khác ngoài 8 kỹ thuật hiện tại.
