# Báo cáo quét log Windows (agent ĐACN)

- Thời điểm tạo: 2026-12-07 15:46:48
- Log: `sysmon_10_11_outlfank_dumpert_and_andrewspecial_memdump.evtx`
- Chế độ: Không SLM (luật + dấu vết bắt buộc)
- Cấu hình: ngưỡng 0.5, 3 ứng viên, mẫu chuỗi `mau_chuoi.json` (sha256 `4255be121581`), luật Startup tắt, commit `528acd4`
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

**Bước 4. Không SLM**: chọn ứng viên điểm cao nhất có đủ dấu vết bắt buộc.

**Bước 5. Kiểm chứng T1003.001**: nằm trong ứng viên: có, đủ dấu vết: có, bằng chứng có thật trong log: 3/3

**Bằng chứng**

- `07:35:37.316 [10] Outflank-Dumpert.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`
- `07:35:37.377 [10] Outflank-Dumpert.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`
- `07:35:50.254 [10] rundll32.exe: C:\Windows\system32\lsass.exe (quyền 0x1fffff)`

