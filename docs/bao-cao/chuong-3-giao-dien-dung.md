# 3.x. Xây dựng giao diện người dùng cho hệ thống

## 3.x.1. Mục tiêu xây dựng giao diện

Giao diện người dùng được xây dựng nhằm hỗ trợ người sử dụng tương tác với hệ thống phát hiện mối đe dọa trên log Windows mà không cần trực tiếp nhập các câu lệnh Python.

Giao diện cho phép tải lên tệp Windows Event Log (`.evtx`), lựa chọn chế độ phân tích, thực hiện quét và theo dõi kết quả. Sau khi phân tích, người dùng có thể xem thông tin tổng quan, danh sách phiên, bằng chứng, quá trình điều tra và cảnh báo.

Giao diện được xây dựng bằng Python và Streamlit trong tệp `src/giao_dien.py`. Thành phần này đóng vai trò lớp tương tác, gọi chương trình phân tích và hiển thị báo cáo được lưu dưới dạng JSON, không thay thế các thành phần phát hiện và điều tra cốt lõi.

## 3.x.2. Các chức năng chính

### a. Quét log và lựa chọn chế độ phân tích

Người dùng có thể tải lên tệp `.evtx` và lựa chọn chế độ xử lý. Hệ thống hỗ trợ phân tích không sử dụng SLM hoặc phân tích có vòng lặp điều tra bằng Agent. Ở chế độ vòng lặp, người dùng có thể thiết lập số lượt điều tra tối đa và tùy chọn tạo cảnh báo.

![Chế độ quét không sử dụng SLM](hinh-anh/Hinh_Chuong3_03.jpg)

*Hình 3.5. Giao diện lựa chọn chế độ quét không sử dụng SLM.*

![Chế độ quét có vòng lặp điều tra](hinh-anh/Hinh_Chuong3_06.jpg)

*Hình 3.6. Thiết lập chế độ quét có vòng lặp điều tra.*

### b. Hiển thị kết quả tổng quan và danh sách phiên

Sau khi phân tích hoàn tất, giao diện hiển thị các thông tin tổng quan như số sự kiện được xử lý, số phiên hoạt động, số phiên có kết luận, số phiên chưa xác nhận và số phiên xảy ra lỗi SLM. Người dùng có thể lựa chọn phiên để xem thông tin chi tiết.

![Kết quả tổng quan](hinh-anh/Hinh_Chuong3_07.jpg)

*Hình 3.7. Kết quả phân tích và danh sách phiên hoạt động.*

### c. Xem chi tiết phiên và quá trình điều tra

Đối với từng phiên, giao diện trình bày thông tin liên quan và kết quả phân tích. Ở chế độ vòng lặp điều tra, người dùng có thể theo dõi số lượt Agent thực hiện, thời gian xử lý, kết quả từng lượt và phần giải thích.

![Chi tiết phiên và quá trình điều tra](hinh-anh/Hinh_Chuong3_08.jpg)

*Hình 3.8. Thông tin chi tiết phiên và quá trình điều tra của Agent.*

### d. Hiển thị bằng chứng và cảnh báo

Giao diện trình bày các bằng chứng liên quan đến phiên được chọn, giúp người dùng kiểm tra cơ sở của kết quả phân tích. Khi có cảnh báo, hệ thống hiển thị kỹ thuật đáng ngờ, nội dung giải thích và khuyến nghị kiểm tra.

![Bằng chứng và cảnh báo](hinh-anh/Hinh_Chuong3_09.jpg)

*Hình 3.9. Bằng chứng và cảnh báo được hiển thị trên giao diện.*

## 3.x.3. Quy trình sử dụng giao diện

Quy trình sử dụng gồm các bước: khởi chạy ứng dụng Streamlit, truy cập giao diện trên trình duyệt, tải lên tệp log `.evtx`, lựa chọn chế độ phân tích, thiết lập tùy chọn điều tra và cảnh báo, sau đó nhấn **Bắt đầu quét**. Khi quá trình hoàn tất, người dùng theo dõi kết quả tổng quan, lựa chọn phiên để xem chi tiết bằng chứng, quá trình điều tra và cảnh báo.

## 3.x.4. Kết quả kiểm thử giao diện

Giao diện đã được kiểm tra trên môi trường Windows với chức năng quét log và hiển thị báo cáo. Ở chế độ vòng lặp điều tra, một lần kiểm thử ghi nhận Agent thực hiện 5 lượt, tổng thời gian 227,61 giây và trạng thái cuối cùng là `KET_LUAN`.

Trong quá trình điều tra, Agent sử dụng kết quả công cụ để kiểm tra dấu vết. Hệ thống từ chối mã kỹ thuật `T1003.001` do không thuộc danh sách ứng viên, sau đó xác minh `T1053.005` là kỹ thuật ứng viên có dấu vết phù hợp. Kết quả kiểm tra ghi nhận bằng chứng tại hai dòng L1 và L2.

Tuy nhiên, phần giải thích của SLM ở lượt cuối vẫn nhắc đến `T1003.001` dù tham số kiểm tra đã chuyển sang `T1053.005`. Đây là hạn chế cần tiếp tục khắc phục; do đó, kết quả kiểm thử chưa đủ cơ sở để khẳng định quá trình điều tra hoàn toàn chính xác.

**Giới hạn kiểm thử:** Việc kiểm thử trực tiếp với log T1 và Dumpert trên máy của thành viên Khôi vẫn cần được thực hiện và bổ sung sau khi có kết quả xác nhận.
