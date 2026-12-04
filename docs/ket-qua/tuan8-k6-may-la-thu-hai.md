# Tuần 8 — K6: báo nhầm trên máy lạ thứ hai (máy chưa thấy)

Đo đêm 3–4/12/2026 trên laptop Khôi, cấu hình khóa `khoa-do-cuoi-tuan8` (commit đo `0e8b629` chỉ thêm danh sách đo,
nay là `data/k6-may-la-thu-hai.csv` sau khi đổi tên file log cho kín đáo; không đổi code). Log Sysmon máy lạ thứ hai (laptop Windows của một người quen ngoài nhóm) từ 25/11 đến 3/12: 34.975 sự kiện, **1.332 phiên**,
toàn bộ là hoạt động bình thường. Nhóm chưa từng xem log này trước khi đo, và đo đúng một lần. Kết quả ghi riêng,
không gộp vào bảng chính của bộ thử (`tuan8-do-cuoi.md`). Log gốc để ngoài repo.

```powershell
$env:SLM_MODEL = "phi4-mini:latest"
python src\danh_gia.py --bo-thu data\k6-may-la-thu-hai.csv --thu-muc D:\DoAnChuyenNganh\log-k6 --che-do khong-slm dieu-tra --khong-do-som --ra output\k6-goc
$env:SLM_MODEL = "phi4mini-tuan8:latest"
python src\danh_gia.py --bo-thu data\k6-may-la-thu-hai.csv --thu-muc D:\DoAnChuyenNganh\log-k6 --che-do dieu-tra --khong-do-som --ra output\k6-ft
```

## Kết quả

| Chế độ | Báo nhầm | Phiên hỏi SLM: số, giây TB, lượt TB | Thời gian chạy |
|---|---|---|---|
| Không SLM (luật + dấu vết) | 0,38% (5/1.332) | - | 21 giây (+ 92 giây nạp log) |
| Vòng lặp, phi4-mini gốc | 0,23% (3/1.332) | 5; 153,0; 5,6 | 773 giây |
| Vòng lặp, fine-tune (D1) | 0,15% (2/1.332) | 5; 114,6; 5,8 | 581 giây |

SLM lỗi: 0. Không SLM: 1.287 phiên BÌNH THƯỜNG ở bước 2, 40 phiên CHƯA XÁC NHẬN (có ứng viên nhưng thiếu dấu vết),
5 phiên KẾT LUẬN.

So với các máy trong bộ thử (không SLM): Thiên tuần 3 0/807, Thiên tuần 4 3/1.704 (0,18%), máy Khôi 15/779 (1,9%).
Máy lạ thứ hai nằm giữa.

## 5 phiên báo nhầm

Cả 5 đều là **T1059.001**. Dấu vết "PowerShell chạy với tham số ẩn / bỏ qua chính sách" khớp vì có `-NoProfile` /
`-nop`, nhưng lệnh thật là truy vấn thông tin máy, không phải tấn công:

| Phiên | Tài khoản | Lệnh PowerShell khiến dấu vết khớp | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune |
|---|---|---|---|---|---|
| #67 | SYSTEM | `powershell -nop -c` truy vấn bản quyền Windows/Office qua WMI (`SoftwareLicensingProduct`) | KẾT LUẬN | hết lượt | hết lượt |
| #1165 | người dùng | `-NoProfile -NonInteractive -Command "Get-CimInstance Win32_ComputerSystem \| ... TotalPhysicalMemory"` | KẾT LUẬN | KẾT LUẬN | KẾT LUẬN |
| #1222 | người dùng | như #1165 | KẾT LUẬN | hết lượt | hết lượt |
| #1239 | người dùng | như #1165 | KẾT LUẬN | KẾT LUẬN | KẾT LUẬN |
| #1259 | người dùng | như #1165 (2 lần) | KẾT LUẬN | KẾT LUẬN | hết lượt |

Các phiên "hết lượt" đều theo đúng kiểu đã thấy ở bộ thử: SLM kết luận một ứng viên **không có dấu vết** (T1003.001
ở #67 và #1259, T1053.005 ở #1222), bị kiểm chứng từ chối, hết 6 lượt. Không lần nào SLM trả BINH_THUONG.

## Đọc kết quả

1. **Trên máy hoàn toàn chưa thấy, agent báo nhầm 0,38% phiên** (5 phiên trong 8 ngày), thấp hơn nhiều so với Sigma
   trên bộ phát triển (5%). Đây là con số báo nhầm sạch nhất của nhóm, vì không ai trong nhóm xem log này trước.
2. **Nguồn báo nhầm duy nhất là dấu vết T1059.001 quá rộng:** chỉ cần `-NoProfile` / `-nop` là khớp. Một chương trình
   trên máy chạy định kỳ lệnh hỏi dung lượng RAM gây ra 4/5 phiên. Hướng sửa sau này: không coi `-NoProfile`,
   `-NonInteractive` một mình là dấu vết, chỉ tính khi kèm mã hóa (`-enc`), tải mã (`DownloadString`, `IEX`) hoặc
   `-ExecutionPolicy Bypass`. **Không sửa trong tuần 8** vì cấu hình đã khóa; nếu sửa phải đo lại trên bộ phát triển
   trước.
3. **SLM giảm báo nhầm 5 → 3 → 2 nhưng không phải vì nhận ra bình thường.** Bằng chứng rõ nhất: #1165, #1222, #1239
   có **cùng một lệnh** làm bằng chứng, vậy mà SLM kết luận tấn công ở #1165 và #1239, còn ở #1222 lại chọn T1053.005
   không có dấu vết rồi hết lượt. Kết quả phụ thuộc danh sách ứng viên và ngữ cảnh, không phụ thuộc lệnh đó có hại hay
   không. Giống kết luận ở `tuan8-do-cuoi.md`.
4. **Chi phí:** 5 phiên hỏi SLM mất 2–2,5 phút mỗi phiên trên CPU, chiếm gần hết thời gian chạy. Không SLM xử lý cả
   8 ngày log trong 21 giây.

## Hạn chế

- Chỉ một máy, 8 ngày; không có tấn công nên chỉ đo được báo nhầm, không đo được phát hiện.
- Không biết chương trình nào chạy lệnh hỏi RAM: bảng phiên chỉ ghi `powershell.exe` và tham số.

Bảng đầy đủ và từng phiên: `output/k6-goc`, `output/k6-ft` trên máy Khôi (không đưa lên repo vì chứa log máy cá nhân).
