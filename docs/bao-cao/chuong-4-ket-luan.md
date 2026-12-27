# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu ở mục 1.3.2, đề tài hoàn thành 5 mục tiêu: xác định sự kiện log của 8 kỹ thuật ATT&CK; xây dựng bộ dữ liệu có nhãn; xây dựng agent 6 bước bằng Python không dùng framework; xây dựng bước kiểm chứng bắt buộc; so sánh 4 SLM và so sánh trước, sau fine-tune. Mục tiêu nối chuỗi tấn công mới thử trên một log do nhóm tự tạo.

Mã nguồn được viết với sự hỗ trợ của công cụ AI như đã khai ở phần đầu báo cáo. Nhóm quyết định phạm vi, phương pháp và cách đo, tự chạy mọi phép đo trên máy của mình.

## 4.2. Trả lời câu hỏi nghiên cứu

Câu hỏi: **với các phiên luật đã nghi ngờ, SLM có giúp bớt báo nhầm mà không làm mất phiên tấn công thật hay không?**

Trả lời: **chưa.** phi4-mini gốc không làm mất phiên nào nhưng chỉ bớt 2 trong 18 báo nhầm, chưa có ý nghĩa thống kê. Bản fine-tune bớt 13 báo nhầm nhưng làm mất 1 trong 7 phiên tấn công, và mức giảm đến từ việc SLM chọn sai mã rồi bị Python chặn, không phải từ việc hiểu log.

Với câu hỏi ban đầu là SLM có giúp phát hiện tốt hơn không, thí nghiệm này chưa trả lời được. SLM chỉ được gọi sau khi luật đã tìm đủ dấu vết, nên kết quả không bắt thêm phiên nào phần lớn do thiết kế, chưa phải bằng chứng về năng lực của SLM.

Nếu bỏ hẳn SLM, agent vẫn phát hiện được như cũ và nhanh hơn nhiều. Phần mất đi là quá trình điều tra từng bước, câu giải thích và cảnh báo bằng tiếng Việt cho người trực.

## 4.3. Hạn chế

- **Phạm vi phát hiện hẹp:** trên bộ thử chỉ bắt được T1003.001 và một phần T1053.005.
- **Bộ dấu vết hẹp:** 18 trong 29 phiên tấn công không có dòng nào khớp dấu vết của đúng kỹ thuật, trong khi dấu vết T1059.001 lại quá rộng.
- **Bộ thử nhỏ và không còn mới:** 29 phiên từ 19 file, đã được đo với cấu hình cũ, có một nhãn đổi sau khi xem kết quả và một số nhãn chưa được đối chiếu từng phiên.
- **SLM phí nhiều lượt:** một phần tư đến một phần ba số lượt là gọi lặp hoặc sai tham số; mỗi phiên mất 2 đến 2,7 phút.
- **Chưa chống chèn lệnh:** nội dung log được đưa thẳng cho SLM, chưa có lớp lọc câu lệnh do kẻ tấn công cài vào.

## 4.4. Hướng phát triển

- Mở rộng dấu vết: thêm sự kiện ghi khóa SAM cho T1136.001, thêm cách tải file khác cho T1105; chỉ tính `-NoProfile` khi đi kèm mã hóa, tải mã hoặc bỏ qua chính sách. Sau đó đo trên bộ thử mới chưa ai xem.
- Cho SLM điều tra một phần phiên bị chặn ở bước 2 và 3, để trả lời câu hỏi ban đầu.
- Đo lại vòng lặp khi lời từ chối không kèm đáp án.
- Bổ sung mẫu bình thường và mẫu nhiều lượt gọi công cụ vào dữ liệu fine-tune.
- Nhờ người ngoài nhóm gán lại nhãn bộ thử.
