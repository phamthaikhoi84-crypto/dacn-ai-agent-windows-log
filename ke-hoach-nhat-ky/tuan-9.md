# Tuần 9 (7/12 – 13/12/2026)

## Nhận xét của thầy về tuần 8

Chưa có (đến 7/12). Theo phiếu theo dõi tiến độ, sau tuần 8 thầy ghi phần trăm công việc hoàn thành và quyết định
được tiếp tục hay không. Khi có nhận xét thì ghi vào đây và chỉnh kế hoạch.

## Mục tiêu tuần

Đề cương (mục 7) ghi tuần 9 là "Giao diện, báo cáo tự động, sửa lỗi", tuần 10 là "Viết báo cáo, slide, quay video
demo". Video demo đã làm xong ở tuần 8, nên tuần 9 làm:

1. **Báo cáo tự động:** mỗi lần quét, agent xuất file báo cáo kèm bằng chứng (đúng "kết quả dự kiến" của đề cương).
2. **Giao diện Streamlit** (công nghệ ghi trong đề cương) đọc báo cáo đó: chọn log, xem từng phiên, từng lượt điều tra,
   cảnh báo.
3. **Báo cáo đồ án đủ 4 chương nháp** theo `[4] Huong dan viet DACN.doc` của khoa (mục "Bố cục báo cáo" bên dưới),
   có số đo cuối và hồ sơ thiết kế UML mà chương 3 yêu cầu.

Nhóm không thi IT Got Talent (quyết 7/12), nên giao diện chỉ cần đủ cho đồ án và demo.

**Quy tắc:**

- Không sửa logic phát hiện (bước 1–5, dấu vết, ngưỡng, mẫu chuỗi) và không đo lại bộ thử: số trong báo cáo là số của
  cấu hình khóa `khoa-do-cuoi-tuan8`. Giao diện và báo cáo tự động chỉ đọc kết quả. Điểm yếu đã biết (dấu vết
  T1059.001 khớp `-NoProfile`, bước 2 bỏ sót T1021.001, T1136.001, T1547.001) ghi vào "Hướng phát triển".
- "Sửa lỗi" trong đề cương chỉ gồm lỗi không đổi kết quả phát hiện (lỗi chạy, lỗi hiển thị, lỗi tài liệu).
- Viết bằng lời của mình, có trích dẫn: khoa quy định báo cáo sao chép trên 20% thì không điểm.
- Mỗi người push nhánh riêng `tuan9-<tên>-<việc>`, commit ghi rõ nội dung, Khôi xem rồi gộp. Không sửa trên web.

**Hạn:** hạn chính **tối T6 11/12**, hạn bù **CN 13/12**.

## Bố cục báo cáo (theo hướng dẫn của khoa)

Báo cáo 40–50 trang (không kể phụ lục), Times New Roman 13, giãn dòng 1,5, lề trên 2 cm, dưới 2,5 cm, trái 3 cm,
phải 2 cm. Tuần 9 viết nháp Markdown trong `docs/bao-cao/`; tuần 10 chuyển sang Word theo mẫu (trang bìa, lời cam
đoan, mục lục, danh mục chữ viết tắt, bảng, hình).

| Chương | Độ dài theo hướng dẫn | Nội dung | Nguồn đã có | File nháp | Người viết |
|---|---|---|---|---|---|
| 1. Tổng quan | 6–8 trang | Giới thiệu đề tài; nghiên cứu và công cụ liên quan (Sigma/Hayabusa, SIEM, LLM trong SOC), có trích dẫn; nhiệm vụ đồ án (tính cấp thiết, mục tiêu, đối tượng, phạm vi 8 kỹ thuật); cấu trúc đồ án | Đề cương `docs/De_cuong_DACN.pdf` (bản v9), `README.md`, `tuan-0-de-cuong.md` (góp ý khi duyệt đề tài) | `chuong-1-tong-quan.md` | Thiên |
| 2. Cơ sở lý thuyết | 15–25 trang | Sysmon và các Event ID dùng; MITRE ATT&CK và 8 kỹ thuật; mô hình ngôn ngữ nhỏ, Ollama, khuôn JSON; agent gọi công cụ; LoRA/QLoRA; phương pháp 6 bước; dữ liệu | `phuong-phap.md`, `du-lieu.md` | `chuong-2-co-so-ly-thuyet.md` | Thiên (2.1–2.4 lý thuyết), Khôi (2.5 Phương pháp, 2.6 Dữ liệu, viết đầy đủ từ `phuong-phap.md`, `du-lieu.md`; đổi 8/12) |
| 3. Kết quả thực nghiệm | 3–10 trang | Thiết kế (UML), cài đặt, giao diện; kết quả: bộ phát triển, fine-tune trước/sau, đo cuối 4 cách, máy lạ thứ hai, lỗi theo Event ID, theo dõi trực tiếp, demo | `danh-gia.md`, `docs/ket-qua/tuan8-*.md`, `docs/demo.md` | `chuong-3-ket-qua-thuc-nghiem.md` | Khôi (thiết kế, kết quả), Dũng (giao diện) |
| 4. Kết luận và kiến nghị | 1–2 trang | Kết quả đạt được, trả lời câu hỏi cốt lõi, hạn chế, hướng phát triển | `tuan-8.md` mục Kết luận tạm, Hạn chế | `chuong-4-ket-luan.md` | Thiên |
| Tài liệu tham khảo | | Xếp theo thứ tự từ điển, đúng mẫu của khoa | | `tai-lieu-tham-khao.md` | Thiên tổng hợp, mỗi người gửi nguồn mình dùng |

## Phân công

### Khôi (agent, thiết kế, kết quả)

| Việc | Xong khi |
|---|---|
| K1. `agent.py --bao-cao <thư mục>`: xuất `bao_cao.json` (mỗi phiên: máy, người dùng, thời gian, ứng viên và điểm, dấu vết, từng lượt điều tra, kết quả, bằng chứng, cảnh báo) và `bao_cao.md` dễ đọc | **T3 8/12** có định dạng JSON và file mẫu (log T1, Dumpert) gửi Dũng |
| K2. Hồ sơ thiết kế UML: sơ đồ ca sử dụng, sơ đồ hoạt động 6 bước, sơ đồ tuần tự vòng lặp điều tra, sơ đồ thành phần (Python, DuckDB, Ollama, Streamlit) | Nháp trong `docs/bao-cao/uml/`, xuất được ảnh |
| K3. Chương 3 phần kết quả: cập nhật `danh-gia.md` mục 3 (đang là số tuần 6) bằng số đo cuối; gộp các bảng tuần 8 | Nháp `chuong-3-ket-qua-thuc-nghiem.md` |
| K4. Dọn `docs/phuong-phap.md`, `docs/danh-gia.md` cũ (trùng tên với bản trong `docs/bao-cao/`); cập nhật README. Sửa `docs/bao-cao/du-lieu.md`, `phuong-phap.md`: bỏ OTRF (chỉ đọc metadata, không dùng log), bỏ "bộ thử chỉ đo một lần" (đã đo ở tuần 5–6 với cấu hình cũ), bỏ câu nhắc "chương Đánh giá". Viết đầy đủ mục 2.5, 2.6 của chương 2 (đổi 8/12) | Không còn 2 bản cùng tên; 2.5, 2.6 đủ nội dung |
| K5. `tuan-9.md` kết quả, phiếu, `ai-logs/` | Đã push |

### Dũng (giao diện)

| Việc | Xong khi |
|---|---|
| D1. `src/giao_dien.py` bằng Streamlit, thêm `streamlit` vào `requirements.txt`: chọn file `.evtx`, chạy `agent.py --bao-cao` (chế độ không SLM hoặc vòng lặp), hiển thị danh sách phiên, chi tiết từng lượt điều tra, cảnh báo; một trang xem bảng kết quả đo cuối từ `docs/ket-qua/` | Chạy được trên log T1 và Dumpert trên máy Khôi |
| D2. Mục "Giao diện" của chương 3: ảnh chụp các màn hình, hướng dẫn chạy | Nháp gửi Khôi, ảnh đã che tên máy |
| D3. Dòng `ai-logs/` tuần 8 và tuần 9; bật 2FA GitHub | Đã push |

Dũng chỉ thêm file mới (`giao_dien.py`) và tài liệu của mình, không sửa `agent.py`, `dieu_tra.py`, `slm.py`. Cần
thêm dữ liệu trong `bao_cao.json` thì nhắn Khôi.

### Thiên (báo cáo: chương 1, 2, 4)

| Việc | Xong khi |
|---|---|
| T1. Chương 1 Tổng quan (6–8 trang), có trích dẫn | Nháp `chuong-1-tong-quan.md` |
| T2. Chương 2 phần lý thuyết 2.1–2.4: Sysmon và Event ID (các trường ProcessGuid, LogonId, GrantedAccess), MITRE ATT&CK (mỗi kỹ thuật 1 đoạn kèm dấu vết), SLM và Ollama (lượng tử hóa, GGUF, khuôn JSON), agent gọi công cụ, LoRA/QLoRA. Mở rộng để cả chương đạt 15–25 trang (bản 8/12 khoảng 7 trang) | Nháp `chuong-2-co-so-ly-thuyet.md` |
| T3. Chương 4 Kết luận và kiến nghị; `tai-lieu-tham-khao.md` theo mẫu của khoa | Nháp |
| T4. Dòng `ai-logs/` tuần 8 và tuần 9; bật 2FA GitHub | Đã push |

## Mốc trong tuần

| Ngày | Khôi | Thiên | Dũng |
|---|---|---|---|
| T2 7/12 | K1 bắt đầu | Dàn ý chương 1, 2 | Cài Streamlit, khung trang |
| T3 8/12 | **K1 xong**, gửi `bao_cao.json` mẫu | Chương 1 | Đọc `bao_cao.json` mẫu |
| T4 9/12 | K2 UML | Chương 1 xong, chương 2 | D1 trang danh sách phiên, chi tiết phiên |
| T5 10/12 | K3 chương 3 kết quả | Chương 2 | D1 chạy quét từ giao diện |
| **T6 11/12 (hạn chính)** | K4, gộp nhánh | Chương 2, 4, tài liệu tham khảo | D2 ảnh và mục Giao diện |
| T7 12/12 – **CN 13/12 (hạn bù)** | `tuan-9.md` | Việc còn dở | Việc còn dở |

## Lộ trình còn lại

| Tuần | Mục tiêu |
|---|---|
| 9 (7/12 – 13/12) | Báo cáo tự động, giao diện, 4 chương nháp, UML |
| 10 (14/12 – 20/12) | Chuyển báo cáo sang Word theo mẫu khoa (trang bìa, lời cam đoan, mục lục, danh mục), slide, sửa theo góp ý, nộp |

## Kết quả

(Điền cuối tuần.)
