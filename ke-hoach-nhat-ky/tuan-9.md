# Tuần 9 (7/12 – 13/12/2026)

## Nhận xét của thầy về tuần 8

Chưa có (đến 7/12). Theo phiếu theo dõi tiến độ, sau tuần 8 thầy ghi phần trăm công việc hoàn thành và quyết định
được tiếp tục hay không. Khi có nhận xét thì ghi vào đây và chỉnh kế hoạch.

Đến 13/12 vẫn chưa có nhận xét riêng cho nhóm. Ngày 12/12 thầy nhắn chung trong nhóm lớp: các nhóm nộp thêm clip, file
báo cáo và slide pptx vì đồ án sắp xong. Việc này đưa vào tuần 10 (mục "Việc chuyển sang tuần 10" bên dưới).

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
| 10 (14/12 – 20/12) | Chuyển báo cáo sang Word theo mẫu khoa (trang bìa, lời cam đoan, mục lục, danh mục), slide pptx, clip (thầy nhắn 12/12), sửa theo góp ý, nộp |

## Kết quả

Cập nhật rạng sáng CN 13/12 (hạn bù). Còn hai việc làm trong ngày 13/12: gộp nhánh `tuan9-dung-chu-thich` (Dũng sửa
mục 3.3.4 và chú thích hình theo ảnh mới, đã xem, đạt) và ghép mục 3.3 của Dũng vào file chương 3.

| Việc | Trạng thái | Commit / file |
|---|---|---|
| K1 báo cáo tự động | Xong | `d76661c`, `78768f4`; `src/bao_cao.py`, `docs/dinh-dang-bao-cao.md`, `docs/bao-cao-mau/` |
| K2 hồ sơ thiết kế UML | Xong, 4 sơ đồ vẽ bằng Mermaid, xuất PNG | `8a941e4`; `docs/bao-cao/uml/` |
| K3 chương 3 phần kết quả | Xong bản nháp | `da0575a`, `d11a23a`; `docs/bao-cao/chuong-3-ket-qua-thuc-nghiem.md` |
| K4 dọn tài liệu cũ, chương 2 mục 2.5–2.6 | Xong | `e94ba2e`, `94f8ecf`; `docs/luu-tru/`, `README.md` |
| K5 `tuan-9.md`, phiếu, `ai-logs/` | Xong | file này |
| Kiểm thử giao diện trên máy Khôi, chụp lại ảnh | Xong | `d04f12f` (gộp nhánh giao diện), `dafb9c1` (ảnh h1, h2, h4) |
| T1 chương 1 | Xong bản nháp | `1a51ada`, `c1b0eb9`, `7119035` (gộp `b53ddb5`, `65ec2eb`) |
| T2 chương 2 mục 2.1–2.4 | Xong bản nháp | `5ff090c`, `db8ac09` (gộp `f24f876`) |
| T3 chương 4, tài liệu tham khảo | Xong bản nháp | `df05a4f`, `1f0a723`, `eb03005` (gộp `a0fb9ac`, `8a5578a`) |
| T4 `ai-logs/`, 2FA | Xong | `7af9570` (gộp `cf17344`); 2FA đã bật |
| D1 giao diện Streamlit | Xong, gộp một phần | `cd53986`, `2dfa142`, `de6d0bf`; gộp `d04f12f` lấy `src/giao_dien.py`, `requirements.txt`, mục 3.3, ảnh h3, h5, dòng `ai-logs/` |
| D2 mục Giao diện của chương 3 | Xong bản nháp, chờ gộp bản sửa | `docs/bao-cao/chuong-3-giao-dien-dung.md`; nhánh `tuan9-dung-chu-thich` (`0867642`) |
| D3 `ai-logs/`, 2FA | Có dòng 8–9/12 (`71d361c`); chưa có dòng 10–13/12, chưa báo 2FA | |

### Báo cáo tự động và giao diện (K1, D1, D2)

- `agent.py --bao-cao <thư mục>` xuất `bao_cao.json` (định dạng bản 1, mô tả ở `docs/dinh-dang-bao-cao.md`) và
  `bao_cao.md`: cấu hình (commit, sha256 mẫu chuỗi, ngưỡng, số lượt), từng phiên, ứng viên và điểm, dấu vết, từng lượt
  điều tra, kiểm chứng, bằng chứng, cảnh báo. `src/bao_cao.py` chỉ ghi lại những gì agent đã tính; khi không bật thì không
  làm gì, nên `danh_gia.py` và `theo_doi.py` không đổi. Kết quả in ra của `agent.py` trước và sau khi thêm giống hệt trên
  log T1, Dumpert và log bình thường demo_nho (16 phiên).
- `src/giao_dien.py` (Dũng): chọn file `.evtx`, chọn chế độ (không SLM hoặc vòng lặp), số lượt, cảnh báo; chạy
  `agent.py --bao-cao` vào `output/tuan9/lan_quet_<giờ>/`; xem tổng quan, danh sách phiên, chi tiết từng lượt, bằng
  chứng, cảnh báo; tab báo cáo mẫu và tab bảng kết quả đo cuối từ `docs/ket-qua/`.
- Kiểm thử trên máy Khôi ngày 12/12, code `d04f12f`, mẫu chuỗi sha256 `4255be121581`, phi4-mini gốc, 6 lượt, có cảnh báo:

| Log | Sự kiện | Phiên | Kết quả | Điểm | Lượt | Giây điều tra |
|---|---|---|---|---|---|---|
| T1 (`tuan7-t1-chuoi-tan-cong.evtx`) | 62 | 7 | 1 kết luận T1136.001, 6 phiên bình thường | 0,989 | 5 | 86,8 |
| Dumpert | 15 | 1 | Kết luận T1003.001 | 0,978 | 6 | 85,0 |

  Với Dumpert, lượt 5 SLM đưa bằng chứng L11 nên bị từ chối (L11 không phải dòng dấu vết, lời từ chối chỉ ra L2, L4, L6,
  L8); lượt 6 sửa thành L2, L4, L6 thì được nhận. Diễn biến giống demo tuần 8.

### Sự cố khi gộp nhánh giao diện

- `de6d0bf` của Dũng sửa `agent.py`, `dieu_tra.py`, `bao_cao.py`, trái quy tắc tuần 9: phiên không có dấu vết vẫn được gửi
  SLM, BINH_THUONG luôn bị từ chối, ứng viên thiếu dấu vết bị bỏ khỏi danh sách mã SLM được chọn. Các thay đổi này đổi kết
  quả phát hiện so với cấu hình đã khóa, nên khi gộp (`d04f12f`) giữ nguyên ba file của main. Ý bỏ ứng viên thiếu dấu vết
  khỏi khuôn JSON (của Dũng) ghi vào chương 4 mục Hướng phát triển, kèm điều kiện phải đo lại trên bộ phát triển.
- Ba ảnh h1, h2, h4 của Dũng lộ tên máy và tài khoản thật, file Word nằm trong repo: bỏ khi gộp. Khôi chạy lại giao diện
  trên máy mình và chụp lại (`dafb9c1`); ảnh chỉ có máy DACN-LAB và máy của log công khai.

### Báo cáo đồ án

- Đủ 4 chương nháp Markdown trong `docs/bao-cao/`, tài liệu tham khảo 16 nguồn, 4 hình UML.
- Độ dài ước tính thô (đếm chữ trong file Markdown, khoảng 450 chữ một trang, chưa tính hình): chương 1 khoảng 2.400
  chữ, 5–6 trang (yêu cầu 6–8); chương 2 khoảng 6.500 chữ, 14–15 trang (yêu cầu 15–25); chương 3 (gồm mục 3.3) khoảng
  4.600 chữ, 10 trang chưa kể hình (yêu cầu 3–10); chương 4 khoảng 1.700 chữ, 4 trang (yêu cầu 1–2). Khi chuyển sang
  Word ở tuần 10 cần đo lại số trang thật; nhiều khả năng phải rút gọn chương 3 và chương 4.

### Việc chuyển sang tuần 10

- Gộp `tuan9-dung-chu-thich`, ghép mục 3.3 vào chương 3, đánh lại số hình (UML là Hình 3.1–3.4, hai hình đang ghi
  "Hình 3.x").
- Dũng bổ sung dòng `ai-logs/` cho việc 10–13/12 và báo đã bật 2FA chưa.
- Yêu cầu thầy nhắn 12/12: clip, file báo cáo, slide pptx. Video demo tuần 8 (https://youtu.be/6STfGPau76Q) chưa có
  giao diện; hỏi thầy hạn nộp, nơi nộp và có cần quay clip mới với giao diện không.
- Chuyển báo cáo sang Word theo mẫu khoa, kiểm tra số trang, kiểm tra tỉ lệ trùng lặp trước khi nộp.

## Nội dung ghi phiếu tiến độ

Phiếu tuần 9 (7/12 – 13/12/2026), 4 dòng:

- Báo cáo tự động cho mỗi lần quét (JSON và Markdown)
- Giao diện Streamlit, kiểm thử trên log T1 và Dumpert
- Hồ sơ thiết kế UML (4 sơ đồ)
- Báo cáo đồ án đủ 4 chương nháp
