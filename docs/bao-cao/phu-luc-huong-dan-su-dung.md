# PHỤ LỤC. HƯỚNG DẪN SỬ DỤNG GIAO DIỆN

## A. Khởi chạy ứng dụng

Mở PowerShell tại thư mục gốc dự án và kích hoạt môi trường Python `.venv` nếu chưa được kích hoạt.

Chạy lệnh:

```powershell
python -m streamlit run src\giao_dien.py
```

Sau khi ứng dụng khởi động, Streamlit hiển thị địa chỉ Local URL. Mở địa chỉ này bằng trình duyệt để sử dụng giao diện.

## B. Thực hiện phân tích log

1. Mở tab **Quét log mới**.
2. Tải lên một hoặc nhiều tệp Windows Event Log có định dạng `.evtx`. Giao diện hiển thị tên và dung lượng các tệp đã chọn.
3. Chọn chế độ phân tích:
   - **Không SLM**: phân tích không sử dụng mô hình ngôn ngữ nhỏ.
   - **Vòng lặp điều tra**: sử dụng Agent có vòng lặp điều tra.
4. Với chế độ **Vòng lặp điều tra**, có thể bật hoặc tắt **Tạo cảnh báo sau khi kết luận** và thiết lập **Số lượt điều tra tối đa** (mặc định 6, giới hạn 1–20).
5. Nhấn **Bắt đầu quét** và chờ hệ thống xử lý.

## C. Xem và theo dõi kết quả

Giao diện có ba tab:

- **Quét log mới**: xem kết quả lần quét, thông tin tổng quan, chi tiết phiên, bằng chứng, kỹ thuật MITRE ATT&CK và lịch sử điều tra. Nếu có cảnh báo, giao diện hiển thị thông tin cảnh báo tương ứng.
- **Báo cáo mẫu**: chọn báo cáo có sẵn và nhấn **Đọc báo cáo mẫu** để xem.
- **Bảng kết quả đồ án**: chọn tài liệu Markdown hoặc CSV trong `docs/ket-qua`. Tài liệu `tuan8-do-cuoi.md` được chọn mặc định nếu có.

## D. Kết thúc ứng dụng

Quay lại cửa sổ PowerShell đang chạy Streamlit và nhấn `Ctrl + C` để dừng ứng dụng.
