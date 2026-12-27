# Phụ lục A. Kết quả chi tiết

## A.1. Phát hiện theo kỹ thuật

Bảng A.1 tách kết quả của Bảng 3.7 theo từng kỹ thuật. T1070.001 không có phiên nào trong bộ thử.

*Bảng A.1. Số phiên bắt đúng theo kỹ thuật*

| Kỹ thuật | Số phiên | A | B | C | Sigma | Agent bỏ sót ở đâu |
|---|---|---|---|---|---|---|
| T1003.001 | 6 | 5 | 5 | 4 | 6 | 1 phiên thiếu dấu vết; C mất thêm babyshark |
| T1053.005 | 4 | 2 | 2 | 2 | 2 | thiếu dấu vết |
| T1059.001 | 1 | 0 | 0 | 0 | 0 | thiếu dấu vết |
| T1021.001 | 3 | 0 | 0 | 0 | 0 | dừng ở bước 2 |
| T1105 | 4 | 0 | 0 | 0 | 2 | 3 phiên dừng ở bước 2, 1 phiên thiếu dấu vết |
| T1136.001 | 7 | 0 | 0 | 0 | 1 | dừng ở bước 2 |
| T1547.001 | 4 | 0 | 0 | 0 | 4 | dừng ở bước 2 |

## A.2. Báo nhầm theo kỹ thuật

Bảng A.2 gộp 4.622 phiên bình thường của bộ thử và máy lạ thứ hai.

*Bảng A.2. Báo nhầm theo kỹ thuật và nguyên nhân*

| Kỹ thuật | Dấu vết | A | B | C | Hoạt động hợp lệ gây ra |
|---|---|---|---|---|---|
| T1053.005 | Event 1 | 10 | 8 | 2 | phần mềm Lenovo tạo tác vụ hẹn giờ |
| T1059.001 | Event 1 | 7 | 6 | 3 | PowerShell có `-NoProfile`; PowerShell ẩn của VS Code |
| T1547.001 | Event 13 | 6 | 5 | 2 | Edge và UniKey ghi khóa Run |
| **Tổng** | | **23** | **19** | **7** | |

## A.3. Theo dõi trực tiếp

Chế độ này đọc kênh Sysmon và PowerShell 4104 của máy đang chạy, 3 giây một lần. Trong 21,1 giờ ngày 26/11/2026, agent đọc 16.581 sự kiện Sysmon và 59 sự kiện 4104. Độ trễ từ lúc có bằng chứng tới lúc báo là 4,9 đến 15,6 giây qua 5 lần thử không dùng SLM. Khi hỏi SLM một lần, độ trễ là 23,4 giây, mới đo một lần. Trong một lần thử khác, lệnh xóa khóa Run bị kết luận nhầm là T1547.001; lỗi này đã được sửa bằng cách chỉ tính thao tác ghi.

## A.4. Đường đi của phiên tấn công trong log T1

Hình A.1 là phiên 1 của log T1 khi có SLM. Ba mã cùng đủ dấu vết, SLM chọn T1136.001 sau 5 lượt.

![](hinh/giao-dien-sau-buoc.png){width=14cm}

*Hình A.1. Sáu bước của phiên 1 trong log T1*

Hình A.2 là cảnh báo SLM viết cho log Dumpert sau khi đã có kết luận.

![](hinh/giao-dien-canh-bao.png){width=12.5cm}

*Hình A.2. Cảnh báo viết cho log Dumpert*

## A.5. Mốc thời gian và phiên bản

Bảng A.3 ghi các mốc cần để đối chiếu với kho mã nguồn.

*Bảng A.3. Mốc thời gian của các lần đo*

| Thời gian | Việc | Phiên bản |
|---|---|---|
| 5/11/2026 | phi4-mini thành mô hình mặc định | 81cd057 |
| 14/11/2026 | Đổi nhãn phiên babyshark | 1137d4d |
| 20-21/11/2026 | So bốn SLM trên bộ thử | 1c7211a |
| 26/11/2026 | Theo dõi trực tiếp 21,1 giờ | - |
| 2/12/2026 | Chốt vòng lặp trên bộ phát triển | 1b52fa2 |
| 3/12/2026 | Khóa cấu hình, đo bộ thử | 322a3ef |
| 26/12/2026 | Tính lại Sigma theo 8 kỹ thuật, kiểm định, kiểm trần dấu vết | - |

Sigma được chạy lại ngày 26/12/2026 bằng Hayabusa 4.5.0 với bộ luật ngày 1/12/2026 (5.021 luật). Kết quả tính trên mọi kỹ thuật trùng khớp lần đo đầu tháng 12, sau đó mới lọc theo 8 kỹ thuật.

Video demo: https://youtu.be/DxSfIzdo0JE (giao diện bản trước) và https://youtu.be/6STfGPau76Q (dòng lệnh).

# Phụ lục B. Hướng dẫn sử dụng giao diện

## B.1. Mở giao diện

Mở PowerShell tại thư mục gốc của mã nguồn rồi chạy lệnh sau. Trình duyệt tự mở trang `http://localhost:8501`. Muốn dừng thì quay lại cửa sổ PowerShell và nhấn Ctrl + C.

```powershell
python -m streamlit run src\giao_dien.py
```

## B.2. Quét một file log

Hình B.1 là trang quét log. Các bước sử dụng:

1. Kéo file `.evtx` vào ô ở cột bên trái.
2. Chọn Không SLM để quét nhanh, hoặc Có SLM để mô hình điều tra từng phiên. Chọn Có SLM thì phải mở Ollama trước.
3. Bấm Quét log. Khi có SLM, từng lượt điều tra hiện ra ngay trên màn hình.

![](hinh/giao-dien-chon-log.png){width=16cm}

*Hình B.1. Trang quét log*

## B.3. Đọc kết quả

Trang kết quả đi từ tổng quát đến chi tiết: số phiên bị nghi, vị trí trên tuyến tấn công, các phiên theo thời gian, rồi sáu bước và bằng chứng của phiên được chọn. Trang Kết quả đo (Hình B.2) trình bày lại Bảng 3.7.

![](hinh/giao-dien-ket-qua.png){width=14cm}

*Hình B.2. Trang kết quả đo*
