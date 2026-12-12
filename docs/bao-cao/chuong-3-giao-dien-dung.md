# 3.3. Xây dựng giao diện người dùng cho hệ thống

## 3.3.1. Mục tiêu xây dựng giao diện

Giao diện người dùng được xây dựng nhằm hỗ trợ người sử dụng tương tác với hệ thống phát hiện mối đe dọa trên log Windows mà không cần trực tiếp nhập các câu lệnh Python.

Giao diện cho phép tải lên tệp Windows Event Log (`.evtx`), lựa chọn chế độ phân tích, thực hiện quét và theo dõi kết quả. Sau khi phân tích, người dùng có thể xem thông tin tổng quan, danh sách phiên, bằng chứng, quá trình điều tra và cảnh báo.

Giao diện được xây dựng bằng Python và Streamlit trong tệp `src/giao_dien.py`. Thành phần này đóng vai trò lớp tương tác, gọi chương trình phân tích và hiển thị báo cáo được lưu dưới dạng JSON, không thay thế các thành phần phát hiện và điều tra cốt lõi.

## 3.3.2. Các chức năng chính

### a. Quét log và lựa chọn chế độ phân tích

Người dùng có thể tải lên tệp `.evtx` và lựa chọn chế độ xử lý. Hệ thống hỗ trợ phân tích không sử dụng SLM hoặc phân tích có vòng lặp điều tra bằng Agent. Ở chế độ vòng lặp, người dùng có thể thiết lập số lượt điều tra tối đa và tùy chọn tạo cảnh báo.



![Chế độ quét có vòng lặp điều tra](hinh-anh/anh-moi/h1.jpg)

*Hình 3.5. Thiết lập chế độ quét có vòng lặp điều tra.*

### b. Hiển thị kết quả tổng quan và danh sách phiên

Sau khi phân tích hoàn tất, giao diện hiển thị các thông tin tổng quan như số sự kiện được xử lý, số phiên hoạt động, số phiên có kết luận, số phiên chưa xác nhận và số phiên xảy ra lỗi SLM. Người dùng có thể lựa chọn phiên để xem thông tin chi tiết.

Ngoài báo cáo của lần quét hiện tại, người dùng có thể mở chức năng báo cáo mẫu để tham khảo cách hệ thống trình bày kết quả phân tích và thông tin các phiên.

![Kết quả tổng quan](hinh-anh/anh-moi/h2.jpg)

*Hình 3.6. Kết quả phân tích và danh sách phiên hoạt động.*

![Giao diện báo cáo mẫu](hinh-anh/anh-moi/h3.jpg)

*Hình 3.7. Giao diện xem báo cáo mẫu của hệ thống.*

### c. Xem chi tiết phiên và quá trình điều tra

Đối với từng phiên, giao diện trình bày thông tin liên quan và kết quả phân tích. Ở chế độ vòng lặp điều tra, người dùng có thể theo dõi số lượt Agent thực hiện, thời gian xử lý, kết quả từng lượt và phần giải thích.


![Chi tiết phiên 5](hinh-anh/anh-moi/h4.jpg)

*Hình 3.8. Thông tin chi tiết phiên số 5 và quá trình điều tra của Agent.*

### d. Hiển thị bằng chứng và cảnh báo

Giao diện trình bày các bằng chứng liên quan đến phiên được chọn, giúp người dùng kiểm tra cơ sở của kết quả phân tích. Khi có cảnh báo, hệ thống hiển thị kỹ thuật đáng ngờ, nội dung giải thích và khuyến nghị kiểm tra.



## 3.3.3. Quy trình sử dụng giao diện

Quy trình sử dụng gồm các bước: khởi chạy ứng dụng Streamlit, truy cập giao diện trên trình duyệt, tải lên tệp log `.evtx`, lựa chọn chế độ phân tích, thiết lập tùy chọn điều tra và cảnh báo, sau đó nhấn **Bắt đầu quét**. Khi quá trình hoàn tất, người dùng theo dõi kết quả tổng quan, lựa chọn phiên để xem chi tiết bằng chứng, quá trình điều tra và cảnh báo.

## 3.3.4. Kết quả kiểm thử giao diện

Giao diện được kiểm thử trên môi trường Windows với chức năng tải tệp EVTX, lựa chọn chế độ quét, hiển thị kết quả phân tích và theo dõi quá trình điều tra của Agent. Trong lần kiểm thử, hệ thống sử dụng tệp log Sysmon có 779 sự kiện, được phân nhóm thành 21 phiên hoạt động. Số lượt điều tra tối đa được cấu hình là 6 lượt.

Kết quả quét ghi nhận 1 phiên ở trạng thái `CHUA_XAC_NHAN`, không phát sinh lỗi SLM. Tại phiên được kiểm tra, Agent phát hiện dấu hiệu liên quan đến kỹ thuật `T1070.001` với điểm số 0,6825. Tuy nhiên, bằng chứng bắt buộc để xác nhận kỹ thuật này, gồm thao tác `wevtutil cl` hoặc `Clear-EventLog`, chưa được tìm thấy. Vì vậy, hệ thống chưa đưa ra kết luận xác nhận mà giữ trạng thái chờ bổ sung bằng chứng.

Trong lần điều tra lại phiên này, Agent sử dụng đủ 6 lượt, thời gian xử lý khoảng 256,6 giây. Tuy nhiên, công cụ truy xuất log quanh mốc tham chiếu còn bị gọi sai cú pháp lặp lại, khiến quá trình điều tra chưa thu thập được bằng chứng cần thiết. Kết quả cho thấy giao diện đã thể hiện được trạng thái và tiến trình điều tra, nhưng khả năng điều tra của Agent vẫn cần được cải thiện.

**Giới hạn kiểm thử:** Kết quả trên mới phản ánh lần kiểm thử với tệp log Sysmon nêu trên. Việc kiểm thử trực tiếp với log T1 và Dumpert trên máy của thành viên Khôi vẫn cần được thực hiện và bổ sung sau khi có kết quả xác nhận.

Để đối chiếu kết quả của hệ thống với các phương pháp và cấu hình thực nghiệm khác trong đồ án, Hình 3.9 trình bày bảng tổng hợp kết quả thực nghiệm.

![Bảng kết quả đồ án](hinh-anh/anh-moi/h5.jpg)

*Hình 3.9. Bảng tổng hợp kết quả thực nghiệm của đồ án.*
