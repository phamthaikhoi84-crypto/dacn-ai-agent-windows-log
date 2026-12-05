# Demo: agent điều tra log tấn công từng bước (tuần 8, K4)

Bản đầu, chạy ngày 2/12/2026 trên laptop của Khôi (CPU, Ollama, phi4-mini), commit `cad7a18`. Toàn bộ nội dung in ra
nằm trong `output/demo-t1.txt` và `output/demo-dumpert.txt` khi chạy lại các lệnh ở mục 2.

**Video demo:** https://youtu.be/6STfGPau76Q (12 phút 40 giây, cả nhóm thuyết minh). Quay ngày 6/12/2026: chạy lại hai lệnh ở
mục 2 với cùng cấu hình; kết quả giống hệt lần 2/12 (cùng công cụ mỗi lượt, cùng kết luận), chỉ thời gian mỗi lượt khác
vài giây. Hai lệnh được chạy trước rồi cuộn lại để trình bày, nên video không có đoạn chờ mô hình. Cuối video là kết quả
đo cuối (`docs/ket-qua/tuan8-do-cuoi.md`).

## 1. Agent làm gì

Với mỗi phiên hoạt động (cùng máy, cùng LogonId), agent đi qua 6 bước:

| Bước | Làm gì | Ai làm |
|---|---|---|
| [1] Gom phiên | Gom sự kiện Sysmon theo máy, LogonId, cây tiến trình | Python |
| [2] So khớp chuỗi | Đổi sự kiện thành ký hiệu hành vi, chấm điểm với mẫu chuỗi đã train, lấy tối đa 3 kỹ thuật ứng viên; điểm dưới 0,5 thì coi là bình thường | Python |
| [3] Dấu vết bắt buộc | Truy vấn DuckDB tìm dấu vết bắt buộc của từng ứng viên | Python + DuckDB |
| [4] Vòng lặp điều tra | SLM tự chọn công cụ mỗi lượt (tra Event ID, tra MITRE, lấy log quanh, kiểm dấu vết, kết luận), tối đa 6 lượt | SLM chọn, Python chạy công cụ |
| [5] Kiểm chứng | Kết luận chỉ được nhận khi mã nằm trong ứng viên, đủ dấu vết, và dòng bằng chứng có thật và là dòng dấu vết. Sai thì trả lý do để SLM điều tra tiếp | Python |
| [6] Cảnh báo | Sau khi đã kết luận, SLM viết giải thích và đề xuất ứng phó từ các dòng bằng chứng đã kiểm chứng | SLM |

Bước [6] chỉ bật khi demo (`--canh-bao`), chạy sau khi đã kết luận nên không đổi kết luận.

## 2. Cách chạy

PowerShell 1: `ollama serve` (hoặc mở ứng dụng Ollama). PowerShell 2, ở thư mục gốc repo:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
python src\agent.py D:\DoAnChuyenNganh\log-chuoi\tuan7-t1-chuoi-tan-cong.evtx --dieu-tra --canh-bao --file-dieu-tra output\demo-t1-chi-tiet.txt | Tee-Object -FilePath output\demo-t1.txt
python src\agent.py D:\DoAnChuyenNganh\log\sysmon_10_11_outlfank_dumpert_and_andrewspecial_memdump.evtx --dieu-tra --canh-bao --file-dieu-tra output\demo-dumpert-chi-tiet.txt | Tee-Object -FilePath output\demo-dumpert.txt
```

## 3. Kịch bản 1: chuỗi tấn công T1 trên máy ảo DACN-LAB

Log `tuan7-t1-chuoi-tan-cong.evtx`: nhóm chạy một chuỗi tấn công trên máy ảo DACN-LAB ngày 24/11/2026 (tải file bằng
certutil, tạo tài khoản bằng `net user`, ghi khóa Run, đọc bộ nhớ lsass, ...). Tên máy, tài khoản `lab` và mật khẩu
`MatKhauThu123!` đều là của máy ảo thử nghiệm.

![Bước 1-3 và lượt 1-2](hinh/demo-t1-1.png)

**Bước 1-3.** 62 sự kiện gom thành 7 phiên. 6 phiên điểm thấp dừng ở bước 2. Phiên #1 (29 sự kiện, 17:08-17:12 UTC)
khớp chuỗi với 3 ứng viên: T1136.001 (0,989), T1003.001 (0,978), T1105 (0,974). DuckDB tìm thấy dấu vết bắt buộc của cả
ba, ví dụ:

```
T1136.001: ĐỦ dấu vết
   17:10:20.611 [1] net.exe: "C:\WINDOWS\system32\net.exe" user dacntest MatKhauThu123! /add
```

**Bước 4, vòng lặp điều tra** (SLM nhận 27 dòng log quanh chỗ nghi vấn, chưa được biết kết quả dấu vết):

| Lượt | SLM chọn | Kết quả công cụ |
|---|---|---|
| 1 | `tra_event_id(10)` | Ý nghĩa Event 10 (mở tiến trình khác, quyền đọc bộ nhớ lsass) |
| 2 | `tra_event_id(10)` lần nữa | Hệ thống báo gọi lặp và **khóa** hành động này |
| 3 | `lay_log_quanh(L5, 2 phút)` | Không có sự kiện mới |
| 4 | `kiem_dau_vet(T1136.001)` | ĐỦ dấu vết ở L15, L16 (`net user dacntest ... /add`) |
| 5 | `ket_luan(T1136.001, [15, 16])` | Qua kiểm chứng |

![Lượt 4-5, kết luận và cảnh báo](hinh/demo-t1-2.png)

**Bước 5-6, kết luận và cảnh báo:**

```
[5] Kiểm chứng T1136.001: nằm trong ứng viên: có | đủ dấu vết: có | bằng chứng có thật: có
    => KẾT LUẬN: T1136.001 (điểm khớp 0.989; 5 lượt, 89.2 giây SLM)
       bằng chứng L15: 17:10:20 [1] ...\powershell.exe chạy ...\net.exe: "C:\WINDOWS\system32\net.exe" user dacntest MatKhauThu123! /add
       bằng chứng L16: 17:10:20 [1] ...\net.exe chạy ...\net1.exe: C:\WINDOWS\system32\net1 user dacntest MatKhauThu123! /add
[6] CẢNH BÁO (SLM viết sau khi đã kết luận, không ảnh hưởng kết luận; bằng chứng là các dòng log ở trên)
       Kỹ thuật: T1136.001 - Create Account: Local Account
       Máy DACN-LAB | người dùng DACN-LAB\lab | 2026-11-24 17:08:04 -> 17:12:43 UTC
       Giải thích: Agent chạy PowerShell, sau đó chạy net.exe với lệnh 'net user dacntest MatKhauThu123!' cho tạo
       tài khoản cục bộ. Sau đó, chạy net1.exe với lệnh 'net user dacntest MatKhauThu123!' cho tạo tài khoản cục bộ.
       Đề xuất: Kiểm tra các tài khoản mới được tạo, xác định quyền của tài khoản, ghi lại thông tin người dùng và quyền.
```

Câu giải thích do SLM viết còn một chỗ chưa đúng: "Agent chạy PowerShell" thật ra là tài khoản `lab` chạy PowerShell.
Phần chắc chắn là kết luận và các dòng bằng chứng (đã qua kiểm chứng ở bước 5); câu giải thích chỉ là phần trình bày.

## 4. Kịch bản 2: Dumpert (bộ kiểm chứng bắt lỗi của SLM)

Log `sysmon_10_11_outlfank_dumpert_and_andrewspecial_memdump.evtx` (mẫu công khai EVTX-ATTACK-SAMPLES): công cụ Dumpert
và AndrewSpecial đọc bộ nhớ lsass.exe để lấy mật khẩu (T1003.001). Kịch bản này cho thấy bước 5 tự bắt lỗi của SLM:

```
-- Lượt 5/6
   Hành động: ket_luan(ma="T1003.001", bang_chung=[11])
   Kết quả: KẾT LUẬN BỊ TỪ CHỐI: không dòng nào trong L11 là sự kiện dấu vết bắt buộc của T1003.001; ...
            Dấu vết bắt buộc của T1003.001 nằm ở dòng L2, L4, L6, L8:
            L2: 07:35:37 [10] ...\Outflank-Dumpert.exe mở bộ nhớ tiến trình ...\lsass.exe (quyền 0x1fffff) -> toàn quyền, CÓ quyền đọc bộ nhớ
            ...
-- Lượt 6/6
   Hành động: ket_luan(ma="T1003.001", bang_chung=[2, 4, 6])
   Kết quả: Kiểm chứng T1003.001: nằm trong ứng viên: có | đủ dấu vết: có | bằng chứng có thật và là dấu vết: có (L2, L4, L6)
```

SLM chọn đúng kỹ thuật nhưng dẫn sai dòng (L11 là dòng chạy AndrewSpecial.exe, không phải dòng đọc bộ nhớ lsass).
Bộ kiểm chứng từ chối, chỉ ra các dòng dấu vết, SLM sửa ở lượt cuối. Cảnh báo:

```
Giải thích: Tiến trình Outflank-Dumpert.exe mở bộ nhớ tiến trình lsass.exe (đường dẫn C:\Windows\system32\lsass.exe)
với quyền toàn quyền, có quyền đọc bộ nhớ. Tiếp theo, tiến trình rundll32.exe mở bộ nhớ tiến trình lsass.exe ...
Đề xuất: Kiểm tra quyền truy cập và hoạt động của tiến trình. Tìm kiếm các tệp hoặc tệp nhật ký bất thường liên quan
đến Outflank-Dumpert.exe và rundll32.exe.
```

File này nằm trong bộ thử; ở đây chỉ dùng để minh họa, không phải số đo.

## 5. Demo cho thấy gì, và chưa làm được gì

- Agent điều tra thật: SLM tự chọn công cụ, Python chạy công cụ, lặp đến khi có kết luận qua kiểm chứng.
- Bước kiểm chứng bắt được lỗi của SLM (dẫn sai dòng, gọi lặp) và trả lý do để SLM sửa, không cần người can thiệp.
- Chưa làm được:
  - phi4-mini còn phí lượt (gọi lặp `tra_event_id(10)` ở cả hai kịch bản; hệ thống khóa sau lần lặp đầu);
  - mỗi phiên chỉ kết luận một kỹ thuật: phiên T1 còn chứa T1105 (certutil), T1003.001 (rundll32 đọc lsass), T1547.001
    (ghi khóa Run) nhưng agent chỉ báo T1136.001;
  - câu giải thích của SLM còn sai chi tiết nhỏ;
  - trên bộ phát triển, vòng lặp với phi4-mini gốc chưa tốt hơn luật + dấu vết (F1 0,537 so với 0,558; xem
    `docs/ket-qua/tuan8-k2-vong-lap.md`). Fine-tune (D1/D2) là phần còn lại có thể thay đổi điều này.
