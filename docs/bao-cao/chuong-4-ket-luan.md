# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu ở Chương 1 (mục 1.3.2), đề tài hoàn thành 5/6: xác định sự kiện log của 8 kỹ thuật ATT&CK; xây dựng bộ dữ liệu log có nhãn và log bình thường, đã khóa cấu hình và đo ở tuần 8; tự viết toàn bộ agent 6 bước bằng Python, gọi thẳng Ollama, không dùng framework dựng sẵn; đảm bảo sai mã kỹ thuật = 0 ở mọi chế độ đo (mục 4.2); so sánh đủ 4 mô hình nhỏ ở tuần 6, không mô hình nào phát hiện nhiều hơn chế độ không SLM (không SLM 7/29, phi4-mini 6/29, qwen3 7/29, llama3.2 6/29, gemma3 6/29). Mục tiêu còn lại — nối các phát hiện rời rạc thành chuỗi tấn công — mới ở mức thử nghiệm bước đầu, kết quả ở Chương 3.

## 4.2. Trả lời câu hỏi nghiên cứu cốt lõi

Câu hỏi cốt lõi: **SLM có giúp agent phát hiện tốt hơn so với chỉ dùng luật + dấu vết bắt buộc hay không?**

Số liệu đo cuối tuần 8, cấu hình đã khóa (29 phiên tấn công, 3.290 phiên bình thường): không SLM 7/29, báo nhầm 0,55% (18), F1 = 0,259; phi4-mini gốc 7/29, báo nhầm 0,49% (16), F1 = 0,269; fine-tune 6/29, báo nhầm 0,15% (5), F1 = 0,300; Sigma (Hayabusa) 15/29, báo nhầm 4,53% (149), F1 = 0,155. Sai mã kỹ thuật = 0 ở cả ba chế độ agent.

Trả lời: **không.** SLM phát hiện đúng số phiên bằng hoặc ít hơn luật + dấu vết; F1 tăng chỉ vì SLM thường chọn ứng viên **thiếu dấu vết**, bị bước kiểm chứng từ chối, phiên thành "chưa xác nhận" — báo nhầm giảm chứ không phát hiện thêm. Cơ chế này còn làm fine-tune mất một phiên tấn công thật (`babyshark_mimikatz_powershell`: chọn nhầm T1053.005 khớp chuỗi cao nhưng thiếu dấu vết, thay vì T1003.001 đúng và đủ dấu vết). Trên log máy lạ thứ hai, báo nhầm cũng giảm dần (5 → 3 → 2) cùng cơ chế trên.

So với Sigma/Hayabusa: Sigma bắt nhiều kỹ thuật hơn (15/29) nhưng báo nhầm nhiều hơn hẳn nên F1 agent vẫn cao hơn; Sigma vượt trội nhất ở T1547.001/T1105, nơi agent bị chặn ở bước so khớp chuỗi trước khi tới được bước kiểm dấu vết.

## 4.3. Hạn chế

- **Điểm nghẽn là bước so khớp chuỗi, không phải SLM:** 17/22 phiên bỏ sót dừng ở bước 2 (ngưỡng 0,5) — mất trắng T1021.001, T1136.001, T1547.001 và 3/4 phiên T1105, do mẫu chuỗi học từ rất ít dữ liệu.
- **Dấu vết T1059.001 (PowerShell) quá rộng:** chỉ cần `-NoProfile`/`-nop` là khớp — gây toàn bộ 5 phiên báo nhầm trên máy lạ thứ hai.
- **Mẫu thử nhỏ:** 29 phiên từ 19 file, khoảng tin cậy 95% còn rộng, chênh lệch 1–2 phiên giữa các chế độ chưa có nhiều ý nghĩa thống kê; bộ thử cũng đã được đo ở tuần 5–6 với cấu hình cũ nên không hoàn toàn "chưa thấy", chỉ log máy lạ thứ hai là chưa ai xem trước khi đo.
- **Chi phí lớn:** mỗi phiên hỏi SLM tốn 2–2,7 phút CPU so với 0,35 giây khi không dùng SLM.

## 4.4. Hướng phát triển

- Giảm phụ thuộc cứng vào ngưỡng điểm ở bước 2: cho phép phiên điểm thấp nhưng đủ dấu vết vẫn đi tiếp, nhắm đúng điểm nghẽn ở mục 4.3.
- Thu hẹp dấu vết T1059.001 (chỉ tính khi kèm mã hóa, tải mã hoặc bypass chính sách) và dùng thêm Event ID 4104.
- Đưa điều kiện dấu vết vào khuôn JSON bước 4, nhắm vào lỗi chính ở mục 4.2.
- Thu thêm dữ liệu cho T1070.001, T1136.001, mẫu BÌNH_THƯỜNG; fine-tune nốt 3 mô hình còn lại; mở rộng kỹ thuật khác nếu còn thời gian.
