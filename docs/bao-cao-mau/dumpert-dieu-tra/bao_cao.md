# Báo cáo quét log Windows (agent ĐACN)

- Thời điểm tạo: 2026-12-07 22:55:31
- Log: `sysmon_10_11_outlfank_dumpert_and_andrewspecial_memdump.evtx`
- Chế độ: Có SLM, vòng lặp điều tra, model `phi4-mini:latest`, tối đa 6 lượt
- Cấu hình: ngưỡng 0.5, 3 ứng viên, mẫu chuỗi `mau_chuoi.json` (sha256 `4255be121581`), luật Startup tắt, commit `d76661c`
- 15 sự kiện, 1 phiên, đã xét 1 phiên

## Tổng kết

| Kết luận tấn công | Chưa xác nhận | SLM lỗi | Bình thường (dừng ở bước 2) |
|---|---|---|---|
| 1 | 0 | 0 | 0 |

| Phiên | Máy | Người dùng | Bắt đầu | Kết quả | Kỹ thuật | Điểm |
|---|---|---|---|---|---|---|
| #1 | alice.insecurebank.local | insecurebank\Administrator | 2019-06-21 07:35:37 | Kết luận tấn công | T1003.001 | 0.978 |

## Phiên #1: Kết luận tấn công T1003.001

- Máy `alice.insecurebank.local`, người dùng `insecurebank\Administrator`, LogonId `0xf6a26`
- 15 sự kiện, 1 cây tiến trình, 2019-06-21 07:35:37.101000 → 2019-06-21 07:36:50.992000 (UTC)
- Lý do: T1003.001 nằm trong ứng viên và đủ dấu vết bắt buộc (bước 5 kiểm chứng đạt).

**Bước 2. Ứng viên** (chuỗi 14 ký hiệu)

- T1003.001 OS Credential Dumping: LSASS Memory (đánh cắp thông tin đăng nhập từ bộ nhớ LSASS): điểm 0.978
- Đoạn khớp nhất: `TAO_TIEN_TRINH:outflank-dumpert.exe > MO_BO_NHO:lsass.exe:DAY_DU > TAO_FILE:*.dmp > MO_BO_NHO:lsass.exe:DAY_DU > TAO_TIEN_TRINH:rundll32.exe > MO_BO_NHO:lsass.exe:DAY_DU`

**Bước 3. Dấu vết bắt buộc**

- T1003.001: ĐỦ
  - Đọc bộ nhớ lsass.exe (Event 10 có quyền PROCESS_VM_READ, trừ tiến trình hệ thống lúc khởi động)
    - `07:35:37.316 [10] Outflank-Dumpert.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`
    - `07:35:37.377 [10] Outflank-Dumpert.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`
    - `07:35:50.254 [10] rundll32.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`

**Bước 4. Có SLM, vòng lặp điều tra** (dieu_tra.py, phi4-mini:latest, 123.2 giây)

6 lượt, kết thúc: KET_LUAN

| Lượt | Hành động | Tham số | SLM nghĩ | Giây |
|---|---|---|---|---|
| 1 | tra_event_id | {"id": 10} | Sự khớp chuỗi cao giữa các dòng mở bộ nhớ tiến trình LSASS và tạo file dumpert.dmp, cùng với việc chạy các tệp liên quan, cho thấy hành vi đáng nghi. | 32.7 |
| 2 | tra_event_id | {"id": 10} | Sự khớp chuỗi giữa các dòng mở tiến trình LSASS và tạo file dumpert.dmp, cùng với việc chạy các tệp liên quan, cho thấy hành vi đáng nghi, đặc biệt là việc mở tiến trình LSASS với quyền đọc bộ nhớ, một dấu hiệu của việc lấy mật khẩu (T1003.001). | 15.6 |
| 3 | lay_log_quanh | {"thoi_diem": "L5", "phut": 2} | Nhận thấy hành động tra_event_id đã được gọi trước đó và không đổi, cần chọn một hành động khác để tiếp tục điều tra. | 12.6 |
| 4 | lay_log_quanh | {"thoi_diem": "L11", "phut": 2} | Lấy thêm sự kiện cùng máy, cùng LogonId trong khoảng thời gian gầnrightarrow Lotte 07:35:50, để so sánh hành vi và tìm dấu vết bắt buộc. | 19.6 |
| 5 | ket_luan | {"ma": "T1003.001", "bang_chung": [11]} | Không có sự kiện mới trong khoảng thời gian gầnrightarrow Lotte 07:36:50, nên kết thúc điều tra bằng việc xác định các mã kỹ thuật hoặc BINH_THUONG. | 15.8 |
| 6 | ket_luan | {"ma": "T1003.001", "bang_chung": [2, 4, 6]} | Gọi lại ket_luan với các dòng dấu vết bắt buộc của T1003.001: [2, 4, 6]. | 26.9 |

**Bước 5. Kiểm chứng T1003.001**: nằm trong ứng viên: có, đủ dấu vết: có

**Bằng chứng**

- `L2: 07:35:37 [10] C:\Users\administrator\Desktop\x64\Outflank-Dumpert.exe mở bộ nhớ tiến trình C:\Windows\system32\lsass.exe (quyền 0x1fffff) -> toàn quyền, CÓ quyền đọc bộ nhớ (tiến trình cha: C:\Windows\System32\cmd.exe)`
- `L4: 07:35:37 [10] C:\Users\administrator\Desktop\x64\Outflank-Dumpert.exe mở bộ nhớ tiến trình C:\Windows\system32\lsass.exe (quyền 0x1fffff) -> toàn quyền, CÓ quyền đọc bộ nhớ (tiến trình cha: C:\Windows\System32\cmd.exe)`
- `L6: 07:35:50 [10] C:\Windows\system32\rundll32.exe mở bộ nhớ tiến trình C:\Windows\system32\lsass.exe (quyền 0x1fffff) -> toàn quyền, CÓ quyền đọc bộ nhớ (tiến trình cha: C:\Windows\System32\cmd.exe)`

**Cảnh báo** (SLM viết sau khi đã kết luận, không ảnh hưởng kết luận): T1003.001 OS Credential Dumping: LSASS Memory (đánh cắp thông tin đăng nhập từ bộ nhớ LSASS)

- Giải thích: Tiến trình Outflank-Dumpert.exe mở bộ nhớ tiến trình lsass.exe (đường dẫn C:\Windows\system32\lsass.exe) với quyền toàn quyền, có quyền đọc bộ nhớ. Tiếp theo, tiến trình rundll32.exe mở bộ nhớ tiến trình lsass.exe (đường dẫn C:\Windows\system32\lsass.exe) với quyền toàn quyền, có quyền đọc bộ nhớ.
- Đề xuất: Kiểm tra quyền truy cập và hoạt động của tiến trình. Tìm kiếm các tệp hoặc tệp nhật ký bất thường liên quan đến Outflank-Dumpert.exe và rundll32.exe.

