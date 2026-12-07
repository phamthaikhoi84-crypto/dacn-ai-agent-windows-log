# Định dạng báo cáo tự động (`bao_cao.json`, tuần 9 K1)

`agent.py --bao-cao <thư mục>` ghi 2 file sau mỗi lần quét:

- `bao_cao.json`: dữ liệu đầy đủ, giao diện Streamlit (`src/giao_dien.py`, D1 của Dũng) chỉ đọc file này.
- `bao_cao.md`: bản dễ đọc cho người phân tích (tổng kết, rồi từng phiên đáng chú ý kèm bằng chứng).

Báo cáo **chỉ ghi lại** những gì agent đã tính (`src/bao_cao.py`), không tính lại điểm, dấu vết hay kết luận. Không
bật `--bao-cao` thì kết quả in ra giống hệt trước (đã so từng dòng trên log T1, Dumpert và một log bình thường 16
phiên, chế độ không SLM). `danh_gia.py`, `theo_doi.py` không bật báo cáo, nên số đo khóa `khoa-do-cuoi-tuan8` không đổi.

## Cách chạy (PowerShell thường, đứng ở thư mục gốc repo)

```powershell
# Không SLM (nhanh, không cần Ollama)
python src\agent.py D:\DoAnChuyenNganh\log-chuoi\tuan7-t1-chuoi-tan-cong.evtx --khong-slm --bao-cao output\bao-cao-t1

# Vòng lặp điều tra + cảnh báo (cần Ollama đang chạy)
python src\agent.py D:\DoAnChuyenNganh\log-chuoi\tuan7-t1-chuoi-tan-cong.evtx --dieu-tra --canh-bao --bao-cao output\bao-cao-t1-slm
```

`--bao-cao` dùng được với `--khong-slm`, `--dieu-tra`, `--canh-bao`, `--phien`, `--chi-tiet`, `--nguong`;
**không** dùng cùng `--phat-lai`. Mỗi lần chạy ghi đè 2 file trong thư mục đó.

File mẫu (chế độ không SLM): `docs/bao-cao-mau/t1-khong-slm/`, `docs/bao-cao-mau/dumpert-khong-slm/`.

## Cấu trúc

```text
{
  "phien_ban_dinh_dang": 1,          // tăng khi đổi cấu trúc; giao diện nên kiểm tra
  "tao_luc": "2026-12-07 22:46:47",  // giờ máy chạy agent
  "cau_hinh": {...},
  "log": ["D:\\...\\file.evtx"],     // như khi gõ lệnh
  "tong_su_kien": 62,
  "so_phien_gom": 7,                 // số phiên gom được
  "tong_ket": {"so_phien_da_xet": 7, "BINH_THUONG": 6, "CHUA_XAC_NHAN": 0, "KET_LUAN": 1, "LOI_SLM": 0},
  "phien": [ {...}, ... ]            // mọi phiên đã xét, theo số thứ tự
}
```

### `cau_hinh`

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `che_do` | `"khong_slm"` \| `"hoi_mot_lan"` \| `"dieu_tra"` | cách làm bước 4 |
| `model` | chuỗi \| null | model Ollama (biến môi trường `SLM_MODEL`), null khi không SLM |
| `nguong`, `so_ung_vien` | số | ngưỡng điểm khớp, số ứng viên tối đa |
| `so_luot` | số \| null | số lượt tối đa của vòng lặp điều tra |
| `canh_bao` | bool | có bật bước [6] viết cảnh báo không |
| `mo_hinh`, `mo_hinh_sha256` | chuỗi | file mẫu chuỗi và 12 ký tự đầu sha256 (bản khóa: `4255be121581`) |
| `luat_startup` | bool | luật Startup (mặc định tắt) |
| `chi_xet_phien` | danh sách số \| null | khi chạy với `--phien` |
| `git_commit` | chuỗi \| null | commit của code lúc chạy |

### Mỗi phần tử của `phien`

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `so` | số | số thứ tự phiên (giống "PHIÊN #" khi agent in ra) |
| `may`, `nguoi_dung`, `logon_id` | chuỗi | máy, người dùng, LogonId |
| `so_su_kien`, `so_cay_tien_trinh` | số | |
| `bat_dau`, `ket_thuc` | chuỗi | thời gian sự kiện đầu, cuối (UTC, như trong log) |
| `do_dai_chuoi`, `chuoi_ky_hieu` | số, danh sách chuỗi | độ dài chuỗi ký hiệu và tối đa 40 ký hiệu đầu |
| `ung_vien` | danh sách | `{"ma", "ten", "diem", "dat_nguong"?, "diem_dat_bang_luat"?}`, xếp điểm giảm dần |
| `diem_cao_nhat` | số | |
| `doan_khop_nhat` | danh sách chuỗi \| null | đoạn chuỗi khớp nhất với ứng viên đầu (chỉ có khi phiên vượt ngưỡng) |
| `luat_startup` | chuỗi \| null | dòng log luật Startup tìm thấy (chỉ khi bật luật) |
| `dau_vet` | đối tượng \| null | bước 3, khóa là mã kỹ thuật: `{"du": bool, "thieu": [tên], "bang_chung": [{"ten", "dong": [dòng log]}]}` |
| `buoc_4` | đối tượng \| null | `{"cach", "nguon", "giay", "so_dong_gui", "tra_ve"}`; `tra_ve` là JSON SLM trả về (hỏi một lần) hoặc lựa chọn của chế độ không SLM |
| `dieu_tra` | đối tượng \| null | chỉ ở chế độ `dieu_tra`: `{"ket_qua", "so_luot", "giay", "giai_thich_cuoi", "luot": [...]}` |
| `dieu_tra.luot[]` | đối tượng | `{"luot", "hanh_dong", "tham_so", "giai_thich" (SLM nghĩ), "ket_qua" (công cụ trả lời), "giay"}` |
| `kiem_chung` | đối tượng \| null | bước 5: `{"ma", "trong_ung_vien", "du_dau_vet", "bang_chung_that", "bang_chung_slm"}` |
| `canh_bao` | đối tượng \| null | chỉ khi `--canh-bao` và đã kết luận: `{"ma", "ten", "giai_thich", "de_xuat", "loi", "giay"}` |
| `buoc_dung` | 2 \| 3 \| 5 | phiên dừng ở bước nào (2: dưới ngưỡng; 3: không ứng viên nào đủ dấu vết; 5: đã qua bước 4) |
| `ket_qua` | `"BINH_THUONG"` \| `"CHUA_XAC_NHAN"` \| `"KET_LUAN"` \| `"LOI_SLM"` | |
| `ma` | chuỗi \| null | mã kỹ thuật; với `CHUA_XAC_NHAN` có thể là `SLM_BINH_THUONG`, `HET_LUOT`, `SLM_BAC` |
| `diem` | số | |
| `ly_do` | chuỗi | một câu giải thích kết quả, để hiển thị |
| `bang_chung` | danh sách chuỗi | dòng log bằng chứng đã kiểm chứng (chỉ khi `KET_LUAN`) |

Phiên `BINH_THUONG` dừng ở bước 2 chỉ có các trường chung (máy, người dùng, thời gian, ứng viên, điểm); các trường
bước 3 trở đi là null. Log máy thật có hàng nghìn phiên bình thường, giao diện nên mặc định lọc bỏ chúng.

## Lưu ý khi hiển thị

- `KET_LUAN` của agent trên log bình thường là **báo nhầm**, không gọi là "đúng".
- Lời giải thích trong `canh_bao` do SLM viết sau khi đã kết luận, có thể sai chi tiết; bằng chứng đáng tin là
  `bang_chung`.
- Ảnh chụp giao diện đưa vào báo cáo phải che tên máy, tên người dùng thật (trừ máy ảo `DACN-LAB` và log công khai).
