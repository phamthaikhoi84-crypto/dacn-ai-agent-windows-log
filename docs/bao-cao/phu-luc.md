# Phụ lục A. Kết quả chi tiết

Phụ lục này giữ các bảng, hình và mô tả chi tiết của mục 3.4 mà Chương 3 chỉ nêu tóm tắt.

## A.1. Phát hiện đúng theo kỹ thuật trên bộ thử

*Bảng A.1. Phát hiện đúng theo kỹ thuật trên bộ thử*

| Kỹ thuật | Số phiên | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Sigma | Agent bỏ sót ở đâu |
|---|---|---|---|---|---|---|
| T1003.001 | 6 | 5 | 5 | 4 | 6 | rdrleakdiag thiếu dấu vết; babyshark: bản fine-tune hết lượt |
| T1053.005 | 4 | 2 | 2 | 2 | 2 | thiếu dấu vết |
| T1059.001 | 1 | 0 | 0 | 0 | 0 | thiếu dấu vết |
| T1021.001 | 3 | 0 | 0 | 0 | 0 (1 sai mã) | dừng ở bước 2 |
| T1105 | 4 | 0 | 0 | 0 | 2 | 3 phiên dừng ở bước 2, 1 phiên thiếu dấu vết |
| T1136.001 | 7 | 0 | 0 | 0 | 1 | dừng ở bước 2 |
| T1547.001 | 4 | 0 | 0 | 0 | 4 | dừng ở bước 2 |

## A.2. Báo nhầm theo kỹ thuật và Event ID

*Bảng A.2. Báo nhầm theo kỹ thuật trên log bình thường chưa dùng để chỉnh (4.622 phiên, gồm bộ thử và máy lạ thứ hai)*

| Kỹ thuật | Event ID của dấu vết | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Hoạt động hợp lệ gây ra |
|---|---|---|---|---|---|
| T1053.005 | 1 (`schtasks /create`) | 10 | 8 | 2 | phần mềm Lenovo tạo tác vụ hẹn giờ |
| T1059.001 | 1 (dòng lệnh PowerShell) | 7 | 6 | 3 | PowerShell `-NoProfile` hỏi thông tin máy; PowerShell ẩn của VS Code |
| T1547.001 | 13 (ghi khóa Run) | 6 | 5 | 2 | Edge, UniKey ghi khóa Run |
| **Tổng** | | **23** | **19** | **7** | |

Toàn bộ báo nhầm nằm ở ba kỹ thuật có dấu vết là Event 1 (tạo tiến trình) hoặc Event 13 (ghi registry). Ở các kỹ
thuật này, phần mềm hợp lệ sinh ra đúng loại sự kiện mà kỹ thuật tấn công để lại. Dấu vết dựa trên Event 10 (đọc bộ
nhớ lsass) không gây báo nhầm nào. Về phía SLM, bước kiểm chứng từ chối kết luận 17 lượt ở bản gốc và 40 lượt ở bản
fine-tune. Lỗi chính là chọn một ứng viên thiếu dấu vết (8 lượt ở bản gốc, 34 lượt ở bản fine-tune), nhất là T1070.001
và T1003.001. Điều này khớp với việc bản fine-tune gần như bỏ qua công cụ `kiem_dau_vet`.

## A.3. Theo dõi trực tiếp

Chế độ theo dõi trực tiếp đọc kênh Sysmon và PowerShell 4104 của chính máy đang chạy, chu kỳ 3 giây. Nhóm chạy chế độ
này liên tục 21,1 giờ trên máy Khôi (26/11/2026), ở chế độ không SLM, có bật luật Startup. Đây là cấu hình của tuần 7,
không phải cấu hình khóa. Trong thời gian đó, agent đọc 16.581 sự kiện Sysmon và 59 sự kiện 4104, theo dõi 502 phiên,
và đưa ra đúng 1 kết luận: chính lần thử ghi file vào thư mục Startup có chủ đích, báo sau 7,8 giây. Agent không có
kết luận sai nào trên 501 phiên dùng máy bình thường. Theo quy tắc ba, cận trên của khoảng tin cậy 95% cho tỷ lệ báo
nhầm là khoảng 0,6% số phiên.

Độ trễ từ lúc có bằng chứng tới lúc agent báo dao động 4,9–15,6 giây qua 5 lần báo đúng ở chế độ không SLM (tạo tác vụ
hẹn giờ, ghi khóa Run, ghi file vào Startup). Ở chế độ có SLM (hỏi một lần, tuần 6) mới đo một lần: 23,4 giây. Trong một lần thử, lệnh xóa khóa
Run lúc dọn dẹp bị kết luận nhầm là T1547.001. Lỗi này đã được sửa ở tuần 8: dấu vết T1547.001 giờ chỉ tính thao tác
ghi giá trị (Event 13) vào đúng các khóa tự khởi động mà MITRE liệt kê.

## A.4. Nối chuỗi tấn công

Trên log chuỗi T1 (chế độ không SLM, cấu hình tuần 7), agent nối 7 kết luận thành một chuỗi 6 kỹ thuật trong 4,2
phút: T1070.001, T1105, T1059.001, T1547.001, T1136.001, T1003.001, T1070.001. Chuỗi này khớp đúng thứ tự của kịch bản
cả 7 bước. Agent tự ghi chú bước "đi lùi" từ giai đoạn Xóa dấu vết sang Xâm nhập; ở đây đó là bước xóa log đầu kịch
bản, không phải lỗi. Vì mới có một log chuỗi do nhóm tự tạo, kết quả này chỉ cho thấy phần nối chuỗi chạy đúng, chưa
đo được tỷ lệ đúng.

![Kết quả nối chuỗi trên log T1](../hinh/tuan7-k2-chuoi-t1-khong-slm.png)

*Hình A.1. Chuỗi tấn công agent nối được trên log T1*

## A.5. Demo vòng lặp điều tra

Hai kịch bản demo được chạy với cấu hình khóa, phi4-mini gốc, có bật bước viết cảnh báo. Video có thuyết minh dài 12
phút 40 giây (https://youtu.be/6STfGPau76Q).

- **Log T1:** phiên #1 có ba ứng viên đều đủ dấu vết. Qua 5 lượt (tra Event ID, bị khóa vì gọi lặp, lấy log quanh,
  kiểm dấu vết, kết luận), SLM kết luận T1136.001 với bằng chứng là hai dòng `net user dacntest ... /add`, mất khoảng 90
  giây SLM.
- **Log Dumpert:** ở lượt 5, SLM kết luận T1003.001 nhưng dẫn sai dòng bằng chứng. Bước kiểm chứng từ chối và chỉ ra
  các dòng dấu vết đúng (Event 10 mở bộ nhớ lsass.exe với toàn quyền). Ở lượt 6, SLM sửa lại và kết luận đúng.

![Lượt 4–5, kết luận và cảnh báo trên log T1](../hinh/demo-t1-2.png)

*Hình A.2. Kết luận và cảnh báo của agent trên log T1*

Demo cho thấy vòng lặp điều tra chạy đúng thiết kế và bước kiểm chứng bắt được lỗi của SLM mà không cần người can
thiệp. Demo cũng cho thấy các hạn chế: phi4-mini còn phí lượt, mỗi phiên chỉ kết luận một kỹ thuật (phiên T1 còn chứa
T1105, T1003.001 và T1547.001 nhưng agent chỉ báo T1136.001), và câu giải thích do SLM viết còn sai chi tiết nhỏ.

# Phụ lục B. Hướng dẫn sử dụng giao diện

## B.1. Khởi chạy ứng dụng

Mở PowerShell tại thư mục gốc dự án. Nếu chưa cài thư viện, chạy `pip install -r requirements.txt` trước.

Chạy lệnh:

```powershell
python -m streamlit run src\giao_dien.py
```

Sau khi ứng dụng khởi động, Streamlit hiển thị địa chỉ Local URL. Mở địa chỉ này bằng trình duyệt để sử dụng giao diện.

## B.2. Thực hiện phân tích log

1. Mở tab **Quét log mới**.
2. Tải lên một hoặc nhiều tệp Windows Event Log có định dạng `.evtx`. Giao diện hiển thị tên và dung lượng các tệp đã chọn.
3. Chọn chế độ phân tích:
   - **Không SLM**: phân tích không sử dụng mô hình ngôn ngữ nhỏ.
   - **Vòng lặp điều tra**: sử dụng Agent có vòng lặp điều tra.
4. Với chế độ **Vòng lặp điều tra**, có thể bật hoặc tắt **Tạo cảnh báo sau khi kết luận** và thiết lập **Số lượt điều tra tối đa** (mặc định 6, giới hạn 1–20).
5. Nhấn **Bắt đầu quét** và chờ hệ thống xử lý.

![](hinh-anh/anh-moi/h1.jpg)

*Hình B.1. Chọn tệp log T1, chế độ vòng lặp điều tra, tối đa 6 lượt và bật tùy chọn tạo cảnh báo, trước khi quét*

## B.3. Xem và theo dõi kết quả

Giao diện có ba tab:

- **Quét log mới**: xem kết quả lần quét, thông tin tổng quan, chi tiết phiên, bằng chứng, kỹ thuật MITRE ATT&CK và lịch sử điều tra. Nếu có cảnh báo, giao diện hiển thị thông tin cảnh báo tương ứng.
- **Báo cáo mẫu**: chọn báo cáo có sẵn và nhấn **Đọc báo cáo mẫu** để xem.
- **Bảng kết quả đồ án**: chọn tài liệu Markdown hoặc CSV trong `docs/ket-qua`. Tài liệu `tuan8-do-cuoi.md` được chọn mặc định nếu có.

![](hinh-anh/anh-moi/h5.jpg)

*Hình B.2. Tab "Bảng kết quả đồ án" mở tài liệu đo cuối trên bộ thử*

## B.4. Kết thúc ứng dụng

Quay lại cửa sổ PowerShell đang chạy Streamlit và nhấn `Ctrl + C` để dừng ứng dụng.
