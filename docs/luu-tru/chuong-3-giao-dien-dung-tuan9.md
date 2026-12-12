# 3.3. Xây dựng giao diện người dùng cho hệ thống

> **Bản lưu trữ (trước đây là `docs/bao-cao/chuong-3-giao-dien-dung.md`): nháp mục 3.3 của Dũng, bản sau khi gộp nhánh `tuan9-dung-chu-thich`. Đã ghép vào `docs/bao-cao/chuong-3-ket-qua-thuc-nghiem.md` mục 3.3 ngày 13/12/2026 (tuần 9); sửa ở file chương 3, không sửa ở đây.**

## 3.3.1. Mục tiêu xây dựng giao diện

Giao diện người dùng được xây dựng nhằm hỗ trợ người sử dụng tương tác với hệ thống phát hiện mối đe dọa trên log Windows mà không cần trực tiếp nhập các câu lệnh Python.

Giao diện cho phép tải lên tệp Windows Event Log (`.evtx`), lựa chọn chế độ phân tích, thực hiện quét và theo dõi kết quả. Sau khi phân tích, người dùng có thể xem thông tin tổng quan, danh sách phiên, bằng chứng, quá trình điều tra và cảnh báo.

Giao diện được xây dựng bằng Python và Streamlit trong tệp `src/giao_dien.py`. Thành phần này đóng vai trò lớp tương tác, gọi chương trình phân tích và hiển thị báo cáo được lưu dưới dạng JSON, không thay thế các thành phần phát hiện và điều tra cốt lõi.

## 3.3.2. Các chức năng chính

### a. Quét log và lựa chọn chế độ phân tích

Người dùng có thể tải lên tệp `.evtx` và lựa chọn chế độ xử lý. Hệ thống hỗ trợ phân tích không sử dụng SLM hoặc phân tích có vòng lặp điều tra bằng Agent. Ở chế độ vòng lặp, người dùng có thể thiết lập số lượt điều tra tối đa và tùy chọn tạo cảnh báo.



![Chế độ quét có vòng lặp điều tra](../bao-cao/hinh-anh/anh-moi/h1.jpg)

*Hình 3.5. Giao diện lựa chọn tệp log T1, chế độ vòng lặp điều tra với số lượt tối đa là 6 và cảnh báo hiển thị trước khi thực hiện quét.*

### b. Hiển thị kết quả tổng quan và danh sách phiên

Sau khi phân tích hoàn tất, giao diện hiển thị các thông tin tổng quan như số sự kiện được xử lý, số phiên hoạt động, số phiên có kết luận, số phiên chưa xác nhận và số phiên xảy ra lỗi SLM. Người dùng có thể lựa chọn phiên để xem thông tin chi tiết.

Ngoài báo cáo của lần quét hiện tại, người dùng có thể mở chức năng báo cáo mẫu để tham khảo cách hệ thống trình bày kết quả phân tích và thông tin các phiên.

![Kết quả tổng quan](../bao-cao/hinh-anh/anh-moi/h2.jpg)

*Hình 3.6. Kết quả phân tích log T1 gồm 62 sự kiện, 7 phiên hoạt động và một kết luận kỹ thuật T1136.001 với điểm số 0,989 sau 5 lượt điều tra, trong thời gian 86,8 giây.*

![Giao diện báo cáo mẫu](../bao-cao/hinh-anh/anh-moi/h3.jpg)

*Hình 3.7. Giao diện xem báo cáo mẫu của hệ thống.*

### c. Xem chi tiết phiên và quá trình điều tra

Đối với từng phiên, giao diện trình bày thông tin liên quan và kết quả phân tích. Ở chế độ vòng lặp điều tra, người dùng có thể theo dõi số lượt Agent thực hiện, thời gian xử lý, kết quả từng lượt và phần giải thích.


![Chi tiết phiên 5](../bao-cao/hinh-anh/anh-moi/h4.jpg)

*Hình 3.8. Quá trình điều tra log Dumpert: lượt 5 bị từ chối do dòng bằng chứng L11 không phải dòng dấu vết thực tế; ở lượt 6, Agent điều chỉnh lựa chọn thành L2, L4 và L6, được hệ thống xác minh và chấp nhận. Kết quả cuối cùng là T1003.001 với điểm số 0,978 sau 6 lượt, trong 85,0 giây.*

### d. Hiển thị bằng chứng và cảnh báo

Giao diện trình bày các bằng chứng liên quan đến phiên được chọn, giúp người dùng kiểm tra cơ sở của kết quả phân tích. Khi có cảnh báo, hệ thống hiển thị kỹ thuật đáng ngờ, nội dung giải thích và khuyến nghị kiểm tra.



## 3.3.3. Quy trình sử dụng giao diện

Quy trình sử dụng gồm các bước: khởi chạy ứng dụng Streamlit, truy cập giao diện trên trình duyệt, tải lên tệp log `.evtx`, lựa chọn chế độ phân tích, thiết lập tùy chọn điều tra và cảnh báo, sau đó nhấn **Bắt đầu quét**. Khi quá trình hoàn tất, người dùng theo dõi kết quả tổng quan, lựa chọn phiên để xem chi tiết bằng chứng, quá trình điều tra và cảnh báo.

## 3.3.4. Kết quả kiểm thử giao diện

Giao diện được kiểm thử trên môi trường Windows với hai bộ dữ liệu log T1 và Dumpert nhằm đánh giá khả năng lựa chọn tệp log, thiết lập chế độ vòng lặp điều tra, hiển thị kết quả phân tích và theo dõi quá trình xác minh bằng chứng của Agent.

Đối với log T1, hệ thống xử lý 62 sự kiện và phân nhóm thành 7 phiên hoạt động. Kết quả ghi nhận một phiên được kết luận liên quan đến kỹ thuật `T1136.001` với điểm số 0,989. Quá trình điều tra của phiên này sử dụng 5 lượt, thời gian xử lý 86,8 giây. Giao diện thể hiện được kết quả tổng quan và thông tin phiên để người dùng theo dõi, kiểm tra.

Đối với log Dumpert, hệ thống xử lý 15 sự kiện thuộc một phiên hoạt động. Trong quá trình điều tra, tại lượt thứ 5, Agent đưa ra dòng L11 làm bằng chứng nhưng dòng này không phải dòng dấu vết thực tế nên bị từ chối. Ở lượt thứ 6, Agent điều chỉnh lựa chọn thành các dòng L2, L4 và L6. Các dòng bằng chứng được xác minh và chấp nhận, cho phép hệ thống đưa ra kết luận kỹ thuật `T1003.001` với điểm số 0,978. Toàn bộ quá trình sử dụng 6 lượt điều tra, thời gian xử lý 85,0 giây.

Hai trường hợp kiểm thử cho thấy giao diện có thể hiển thị kết quả phân tích, trạng thái điều tra, số lượt thực hiện và thời gian xử lý. Đặc biệt, trường hợp Dumpert minh họa cơ chế kiểm chứng bằng chứng: hệ thống không chấp nhận dòng bằng chứng không hợp lệ và chỉ chấp nhận các dòng dấu vết được xác minh. Điều này giúp hạn chế việc đưa ra kết luận khi cơ sở bằng chứng chưa đáp ứng yêu cầu.

Để đối chiếu kết quả của hệ thống với các phương pháp và cấu hình thực nghiệm khác trong đồ án, Hình 3.9 trình bày bảng tổng hợp kết quả thực nghiệm.

![Bảng kết quả đồ án](../bao-cao/hinh-anh/anh-moi/h5.jpg)

*Hình 3.9. Bảng tổng hợp kết quả thực nghiệm của đồ án.*
