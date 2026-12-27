# Sản phẩm nộp cuối kỳ (bản sửa 27/12/2026)

Đề tài: **Xây dựng AI Agent sử dụng mô hình ngôn ngữ nhỏ phát hiện mối đe dọa dựa trên log Windows**
GVHD: Đinh Phương Nam. Nhóm: Phạm Thái Khôi (2380601102), Trần Trọng Thiên (2380602102), Nguyễn Châu Anh Dũng
(2380600296). Lớp 23DTHE3.

| File | Nội dung |
|---|---|
| `bao-cao-dacn.docx` | Báo cáo Word theo mẫu khoa, 61 trang, thân bài từ trang 12 đến 54 |
| `bao-cao-dacn.pdf` | Bản PDF của báo cáo |
| `slide-dacn.pptx` | Slide trình bày, 17 slide |
| `kiem-tra-trung-lap.pdf` | Kết quả kiểm tra trùng lặp của **bản cũ ngày 20/12/2026** (4%), chưa phải của bản này |

Các điểm chính đã sửa theo nhận xét ngày 26/12/2026:

- So với Sigma trên cùng 8 kỹ thuật, có kiểm định McNemar và bootstrap; bỏ kết luận F1 của agent cao hơn Sigma.
- Khai việc đổi nhãn phiên babyshark và ghi kết quả theo cả hai nhãn.
- Tách số báo nhầm theo từng máy, nêu số phiên nằm ngoài khả năng của bộ dấu vết.
- Khai báo phần dùng công cụ AI, thêm bảng phân công, vẽ lại 4 sơ đồ, thêm 22 ca kiểm tra tự động.

Số liệu tính lại: `docs/ket-qua/tinh-lai-26-12.md`. Số đo gốc là của cấu hình khóa, tag `khoa-do-cuoi-tuan8`.
Bản nộp ngày 20/12/2026 xem ở tag `nop-cuoi-ky`.

Clip demo (3 phút 18 giây, quay với giao diện bản trước): https://youtu.be/DxSfIzdo0JE

File Word dựng từ các file Markdown trong `docs/bao-cao/` bằng `docs/bao-cao/xuat_word.py`.
