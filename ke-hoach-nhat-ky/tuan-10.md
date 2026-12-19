# Tuần 10 (14/12 – 20/12/2026)

## Nhận xét của thầy về tuần 9

Chưa có (đến 14/12). Ngày 12/12 thầy nhắn chung trong nhóm lớp: các nhóm nộp thêm **clip, file báo cáo và slide pptx**.
Đây là tuần cuối, nên toàn bộ tuần 10 dành cho việc hoàn thiện và nộp ba sản phẩm này.

## Mục tiêu tuần

Đề cương (mục 7) ghi tuần 10 là "Viết báo cáo, slide, quay video demo". Tuần 10 làm:

1. **Báo cáo đồ án bản Word** theo `[4] Huong dan viet DACN.doc` và `[3] Trang bia DACN.doc` của khoa, xuất thêm PDF.
2. **Slide pptx** trình bày đồ án.
3. **Clip demo mới có giao diện** (video tuần 8 https://youtu.be/6STfGPau76Q chưa có giao diện).
4. Kiểm tra số trang, định dạng, tỉ lệ trùng lặp; nộp; gắn tag `nop-cuoi-ky` cho phiên bản nộp.

### Hạn và cách nộp

Nhóm không chờ thầy trả lời mà làm luôn theo giả định dưới đây (quyết 15/12); thầy góp ý hay đổi yêu cầu thì nhóm sửa theo.

| Mục | Giả định |
|---|---|
| Hạn nộp clip, báo cáo, slide | **CN 20/12** (hết tuần 10) |
| Nơi nộp, định dạng | LMS CMP436 như các tuần báo cáo online; báo cáo nộp cả Word và PDF, slide pptx, clip đăng YouTube (không công khai) kèm link |
| Bản in | Chưa in; PDF để sẵn đúng khổ A4, in được ngay nếu thầy yêu cầu bìa cứng (theo hướng dẫn của khoa) |
| Trình bày | Slide đủ cho khoảng 10–15 phút |
| Clip | Quay mới có giao diện, 3–5 phút |

Thầy nhắn hạn hoặc yêu cầu khác thì Khôi sửa mốc trong file này và báo nhóm.

**Quy tắc:**

- **Không sửa code** (`src/`), không đo lại. Mọi số trong báo cáo, slide và clip là số của cấu hình khóa
  `khoa-do-cuoi-tuan8` và kết quả kiểm thử giao diện ngày 12/12 (`tuan-9.md`). Chỉ sửa lỗi tài liệu.
- **Nội dung sửa trên file Markdown** trong `docs/bao-cao/` đến hạn chốt **T5 17/12**. Sau hạn chốt, chỉ một người sửa
  file Word là **Thiên** (Word không gộp được trên git); ai thấy lỗi thì nhắn Thiên số trang, câu sai, câu sửa.
- Viết bằng lời của mình, có trích dẫn: khoa quy định báo cáo sao chép trên 20% thì không điểm.
- Ảnh trong báo cáo, slide, clip không lộ tên máy, tài khoản thật hay đường dẫn `D:\...` (chỉ DACN-LAB và máy của log công
  khai). Clip quay trên máy Khôi, không mở mục "Thông tin cấu hình" của giao diện.
- Mỗi người push nhánh riêng `tuan10-<tên>-<việc>`, commit ghi rõ nội dung, Khôi xem rồi gộp. Không sửa trên web,
  không đưa file Word, ảnh chụp màn hình chưa che tên máy hay file ngoài phạm vi được giao vào nhánh.

## Độ dài báo cáo

Ước tính tuần 9 (đếm chữ trong Markdown, khoảng 450 chữ một trang, chưa tính hình). Số trang thật đo ở K1 (T3 15/12)
sẽ ghi thêm vào cột "Đo trong Word".

| Phần | Theo hướng dẫn | Ước tính tuần 9 | Đo trong Word | Việc cần làm | Người làm |
|---|---|---|---|---|---|
| Phụ bìa, lời cam đoan, mục lục, danh mục chữ viết tắt, bảng, hình | | Chưa có | khoảng 6 (ước tính) | Làm mới theo mẫu khoa | Thiên |
| 1. Tổng quan | 6–8 trang | 5–6 | **7** | Thêm khoảng 1 trang, ưu tiên mục 1.2 (nghiên cứu liên quan, có trích dẫn) | Thiên |
| 2. Cơ sở lý thuyết | 15–25 trang | 14–15 | **19** | Thêm 2–3 trang ở 2.1–2.4 (chia tiểu mục, có bảng Event ID, ví dụ một sự kiện Sysmon); 2.5–2.6 giữ, chỉnh câu chữ | Thiên (2.1–2.4), Khôi (2.5–2.6) |
| 3. Kết quả thực nghiệm | 3–10 trang | khoảng 10, chưa kể 11 hình, 6 bảng | **18** (phải cắt 8) | Rút về tối đa 10 trang kể cả hình: giữ UML, môi trường, bảng kết quả chính; chuyển phần chi tiết sang Phụ lục; rút chú thích hình dài (Hình 3.8) | Khôi (3.1, 3.2, 3.4, 3.5), Dũng (3.3) |
| 4. Kết luận và kiến nghị | 1–2 trang | khoảng 4 | **4** (phải cắt 2) | Rút về 2 trang | Thiên |
| Tài liệu tham khảo | | 16 nguồn, chưa đánh số | **2** | Đánh số `[1]`, `[2]`... theo thứ tự từ điển đúng mẫu khoa; sửa trích dẫn trong 4 chương cho khớp số | Thiên |
| Phụ lục | Không tính vào 40–50 trang | Chưa có | | Hướng dẫn cài đặt và chạy, bảng chi tiết chuyển từ chương 3, ảnh giao diện phụ, link GitHub và clip | Khôi, Dũng |

Tổng phần chính nhắm khoảng **40–45 trang**, không quá 50 trang.

**Đo ngày 16/12 (K1)**, bản `main` sau khi gộp T1, T2 của Thiên: dựng Word bằng `docs/bao-cao/xuat_word.py` (pandoc, định
dạng theo hướng dẫn của khoa, phông Liberation Serif cùng kích thước chữ với Times New Roman), xuất PDF bằng LibreOffice
rồi đếm trang. Bốn chương và tài liệu tham khảo hiện là **50 trang**, cộng phần đầu khoảng 6 trang là khoảng 56, vượt
giới hạn 50. Cắt chương 3 còn 10 trang và chương 4 còn 2 trang thì còn khoảng 46 trang. Bản nháp để ở
`D:\DoAnChuyenNganh\bao-cao-word\ban-nhap-k1.docx` (không đưa lên repo).

Cùng lúc K1 đánh số các bảng chưa có tên hoặc còn ghi "Bảng 2.x": Bảng 1.1 (8 kỹ thuật theo giai đoạn), Bảng 2.1–2.7
(thêm tên cho bảng Event ID), Bảng 4.1 (kết quả đo cuối); các chỗ ghi "bảng dưới" đổi thành số bảng.

**K2 (16/12):** rút gọn phần của Khôi trong chương 3 (3.1, 3.2, 3.4, 3.5): các hình UML đặt kích thước cố định; mục
3.4.5 gộp với phân tích lỗi; mục 3.4.7 gộp nối chuỗi với demo; Bảng 3.5, 3.6 và Hình 3.10, 3.11 chuyển sang file mới
`docs/bao-cao/phu-luc.md` (Phụ lục A, đánh số Bảng A.1, A.2, Hình A.1, A.2). Script dựng Word thêm Phụ lục, bảng trải hết
vùng chữ, chữ trong bảng 12 pt. Đo lại (`ban-nhap-k2.docx`): chương 3 còn **14 trang** (3.1–3.2: 4; 3.3 của Dũng: 5;
3.4–3.5: 5), chương 4 vẫn 4, Phụ lục A 4 trang (không tính vào giới hạn). Sau khi Dũng rút 3.3 còn khoảng 2 trang và
Thiên rút chương 4 còn 2 trang, phần chính còn khoảng 39 trang, cộng phần đầu khoảng 45 trang.

## Kiểm tra định dạng trước khi nộp

Theo hướng dẫn của khoa:

- [ ] A4, Times New Roman 13, giãn dòng 1,5; lề trên 2 cm, dưới 2,5 cm, trái 3 cm, phải 2 cm; số trang ở giữa bên dưới.
- [ ] Tiêu đề chương 16 đậm; mục 14 đậm; tiểu mục 14 nghiêng; tiểu mục con 13 gạch chân; không đánh số sâu hơn 4 cấp.
- [ ] Mỗi nhóm tiểu mục có ít nhất 2 tiểu mục (không có 2.1.1 mà thiếu 2.1.2).
- [ ] Chỉ dùng số tự nhiên, không số La Mã.
- [ ] Tên bảng ở **trên** bảng, tên hình ở **dưới** hình; đánh số theo chương (Hình 3.4, Bảng 3.2); trong bài nhắc đúng số.
- [ ] Bỏ mục "Tài liệu tham khảo dùng trong chương này" ở cuối mỗi chương; chỉ còn một danh mục chung.
- [ ] Chữ viết tắt được giải thích ở lần đầu; danh mục chữ viết tắt xếp A, B, C.
- [ ] Trang bìa đúng mẫu: tên đề tài "Xây dựng AI Agent sử dụng mô hình ngôn ngữ nhỏ phát hiện mối đe dọa dựa trên log
      Windows", ngành, chuyên ngành, giảng viên hướng dẫn, 3 sinh viên kèm MSSV và lớp, "TP. Hồ Chí Minh, 2026".
- [ ] Số liệu trong báo cáo, slide và clip khớp nhau và khớp `docs/ket-qua/`.
- [ ] Tỉ lệ trùng lặp dưới 20% (nhóm nhắm dưới 15% cho an toàn).

## Phân công

### Khôi (bản Word nháp, chương 3, slide, quay clip, nộp)

| Việc | Xong khi |
|---|---|
| K1. Dựng bản Word nháp tự động từ 4 chương Markdown (pandoc, file mẫu kiểu chữ theo quy định của khoa); đo số trang thật từng chương, ghi vào bảng "Độ dài báo cáo", gửi nhóm | **T3 15/12** |
| K2. Rút gọn chương 3 (3.1, 3.2, 3.4, 3.5) về phần của mình; chỉnh 2.5–2.6; viết Phụ lục (hướng dẫn chạy, bảng chi tiết) | **T5 17/12** (hạn chốt nội dung) |
| K3. Slide pptx khoảng 15 slide: đề tài, bài toán, dữ liệu, phương pháp 6 bước, vòng lặp điều tra, kết quả có/không SLM và trước/sau fine-tune, so sánh Sigma, báo nhầm máy lạ, demo, hạn chế, hướng phát triển | **T6 18/12** |
| K4. Quay clip trên máy mình theo kịch bản của Dũng: giao diện quét log T1 và Dumpert (chế độ vòng lặp điều tra) | **Tối T4 16/12**, gửi file gốc cho Dũng |
| K5. Gộp nhánh, tạo lại bản Word sau hạn chốt giao Thiên; `tuan-10.md` kết quả, phiếu tiến độ, `ai-logs/`; cập nhật bảng tuần trong `ke-hoach-nhat-ky/README.md`; đưa file nộp vào `docs/nop-cuoi-ky/`, gắn tag `nop-cuoi-ky`; nộp | **CN 20/12** |

### Thiên (nội dung chương 1, 2, 4, tài liệu tham khảo, hoàn thiện file Word)

| Việc | Xong khi |
|---|---|
| T1. Chương 1 thêm khoảng 1 trang; chương 2 mục 2.1–2.4 thêm 2–3 trang; chương 4 rút về 2 trang | **T5 17/12**, trên nhánh `tuan10-thien-noi-dung` |
| T2. Tài liệu tham khảo đánh số theo thứ tự từ điển, đúng mẫu khoa (sách, bài báo, kỷ yếu, trang web); sửa trích dẫn trong 4 chương thành `[n]` cho khớp | **T5 17/12** |
| T3. Hoàn thiện file Word từ bản Khôi giao: phụ bìa, lời cam đoan, mục lục tự động, danh mục chữ viết tắt, danh mục bảng, danh mục hình, đánh số trang, chạy đủ danh sách "Kiểm tra định dạng"; xuất PDF | **T7 19/12** gửi bản cho nhóm đọc chéo |
| T4. Dòng `ai-logs/` tuần 10 | Đã push |

### Dũng (mục 3.3, clip, kiểm tra trùng lặp)

| Việc | Xong khi |
|---|---|
| D1. Rút mục 3.3 Giao diện còn khoảng 2 trang, giữ 2–3 hình; phần hướng dẫn sử dụng chuyển sang Phụ lục | **T5 17/12**, trên nhánh `tuan10-dung-giao-dien` |
| D2. Kịch bản clip 3–5 phút (từng cảnh, thao tác, lời thuyết minh) gửi Khôi; sau khi Khôi quay thì biên tập: cắt đoạn chờ SLM, thêm chú thích, phụ đề nếu cần; gửi file mp4 | Kịch bản **T3 15/12**, mp4 **T6 18/12** |
| D3. Kiểm tra tỉ lệ trùng lặp bản Word (công cụ nhóm tiếp cận được) và rà chính tả, chữ viết tắt; gửi Thiên danh sách đoạn cần viết lại kèm tỉ lệ | **T7 19/12** |
| D4. Dòng `ai-logs/` tuần 10 | Đã push |

Dũng chỉ sửa `chuong-3-ket-qua-thuc-nghiem.md` mục 3.3 và file phụ lục của mình, không sửa `src/`, không commit file Word,
video hay ảnh chưa che tên máy.

## Mốc trong tuần

| Ngày | Khôi | Thiên | Dũng |
|---|---|---|---|
| T2 14/12 | Kế hoạch tuần 10 | Đọc kế hoạch | Đọc kế hoạch |
| T3 15/12 | **K1**: Word nháp, số trang thật | T1 chương 1 | **D2 kịch bản clip** |
| T4 16/12 | K2 chương 3; **tối quay clip** | T1 chương 2, 4 | D1 mục 3.3 |
| **T5 17/12 (chốt nội dung)** | Gộp nhánh, tạo lại Word giao Thiên | T1, T2 xong | D1 xong, biên tập clip |
| T6 18/12 | K3 slide xong | T3 ghép Word | **mp4 xong** |
| T7 19/12 | Đọc chéo bản Word, slide | **T3 gửi bản đọc chéo** | **D3 trùng lặp, chính tả** |
| **CN 20/12** | Sửa cuối, nộp, tag, K5 | Sửa theo góp ý, xuất PDF | Đọc lại slide, clip |

Nếu thầy nhắn hạn sớm hơn 20/12 thì dồn mốc lên; nếu muộn hơn thì giữ hạn chốt nội dung T5 17/12 và dùng thời gian dư để
đọc chéo kỹ hơn.

## Lộ trình

| Tuần | Mục tiêu |
|---|---|
| 10 (14/12 – 20/12) | Báo cáo Word theo mẫu khoa, slide pptx, clip có giao diện, kiểm tra trùng lặp, nộp |

## Kết quả

(Cập nhật cuối tuần.)

- Clip demo có giao diện (K4 quay 17/12, Dũng ghép và thu thuyết minh, Khôi thêm khung giới thiệu và tăng âm lượng 19/12):
  https://youtu.be/wwV8o710P0s, 3 phút 15 giây, chế độ không công khai.

## Nội dung ghi phiếu tiến độ

Phiếu tuần 10 (14/12 – 20/12/2026), dự kiến:

- Báo cáo đồ án hoàn chỉnh theo mẫu khoa (Word, PDF)
- Slide trình bày
- Clip demo có giao diện
- Nộp sản phẩm cuối kỳ
