# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu đề ra ở Chương 1 (mục 1.3.2), 5/6 mục tiêu đã hoàn thành
đầy đủ:

1. **MITRE ATT&CK và các sự kiện log của 8 kỹ thuật** — hoàn thành (Chương
   2, mục 2.1–2.2).
2. **Bộ dữ liệu log tấn công có nhãn và log bình thường** — hoàn thành
   (Chương 2, mục 2.6), đã khóa cấu hình và đo chính thức ở tuần 8.
3. **Tự viết agent bằng Python, không dùng framework dựng sẵn** — hoàn
   thành: toàn bộ 6 bước (Chương 2, mục 2.5) đều tự viết, gọi thẳng Ollama.
4. **Bước kiểm chứng bắt buộc bằng dấu vết log** — hoàn thành: kết luận sai
   mã kỹ thuật = 0 ở mọi chế độ đo trên bộ thử chính thức (mục 4.2).
5. **Nối các phát hiện rời rạc thành chuỗi tấn công** — mới ở mức thử
   nghiệm bước đầu (`src/chuoi_tan_cong.py`), kết quả định lượng ở Chương 3.
6. **So sánh 4 mô hình nhỏ, trước/sau fine-tune** — hoàn thành: tuần 6 đã
   so sánh đủ 4 mô hình trên bộ thử, không mô hình nào phát hiện nhiều hơn
   chế độ không SLM (không SLM 7/29, phi4-mini 6/29, qwen3 7/29, llama3.2
   6/29, gemma3 6/29); so sánh trước/sau fine-tune mới làm trên phi4-mini.

## 4.2. Trả lời câu hỏi nghiên cứu cốt lõi

Câu hỏi cốt lõi (hình thành từ góp ý của giảng viên hướng dẫn qua GitHub
sau tuần 4, khi nhóm bỏ hướng tầng rộng 144 kỹ thuật để tập trung làm sâu 8
kỹ thuật — Chương 2, mục 2.5.6): **SLM có giúp agent phát hiện tốt hơn so
với chỉ dùng luật + dấu vết bắt buộc (không có SLM) hay không?**

Số liệu đo cuối trên bộ thử cố định, cấu hình đã khóa, đo đúng một lần ở
tuần 8 (`docs/ket-qua/tuan8-do-cuoi.md`), tóm tắt ở Bảng 4.1:

*Bảng 4.1. Kết quả đo cuối trên bộ thử, cấu hình đã khóa (29 phiên tấn công, 3.290 phiên bình thường)*

| Chế độ | Đúng/29 | Sai mã | Báo nhầm/3.290 | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Không SLM (luật + dấu vết) | 7 | 0 | 0,55% (18) | 0,280 | 0,241 | 0,259 |
| Vòng lặp, phi4-mini gốc | 7 | 0 | 0,49% (16) | 0,304 | 0,241 | 0,269 |
| Vòng lặp, fine-tune (D1) | 6 | 0 | 0,15% (5) | 0,545 | 0,207 | 0,300 |
| Sigma (Hayabusa) | 15 | 1 | 4,53% (149) | 0,091 | 0,517 | 0,155 |

Trả lời: **không.** Cả SLM gốc lẫn SLM sau fine-tune phát hiện đúng số
phiên bằng hoặc ít hơn (7/29, 6/29) so với chỉ dùng luật + dấu vết (7/29).
F1 tăng dần (0,259 → 0,269 → 0,300) nhưng **không phải vì SLM phát hiện
thêm hay nhận ra hoạt động bình thường** — toàn bộ chênh lệch đến từ báo
nhầm giảm, và báo nhầm giảm là vì SLM chọn một ứng viên **thiếu dấu vết bắt
buộc**, bị bước kiểm chứng từ chối liên tục tới hết 6 lượt, phiên thành
"chưa xác nhận" thay vì "kết luận" — không lần nào SLM tự trả lời
BÌNH_THƯỜNG. Cơ chế này còn làm fine-tune mất một phiên tấn công thật từng
phát hiện đúng (`babyshark_mimikatz_powershell`): SLM chọn ứng viên điểm
khớp chuỗi cao nhất T1053.005 (**thiếu dấu vết**) thay vì ứng viên đúng,
**đủ dấu vết**, T1003.001.

Điểm mạnh duy nhất được xác nhận: bước kiểm chứng làm đúng việc của nó —
**kết luận sai mã kỹ thuật = 0 ở cả ba chế độ**. Trên log máy lạ thứ hai
(`docs/ket-qua/tuan8-k6-may-la-thu-hai.md`, 1.332 phiên, 8 ngày, chưa ai
xem trước), báo nhầm cũng giảm dần (5 → 3 → 2) bằng đúng cơ chế trên, không
phải SLM nhận ra bình thường — bằng chứng: ba phiên cùng một lệnh
PowerShell nhưng SLM kết luận khác nhau.

So với Sigma/Hayabusa: Sigma bắt nhiều kỹ thuật hơn (15/29 so với 7/29)
nhưng báo nhầm nhiều hơn hẳn (149 so với 18/16/5), nên F1 agent (0,259–
0,300) vẫn cao hơn Sigma (0,155). Sigma vượt trội ở T1547.001 và T1105:
agent bị chặn ngay ở bước so khớp chuỗi vì mẫu chuỗi chưa khớp biến thể
trong bộ thử, chưa tới được bước kiểm dấu vết (dù đã có luật dấu vết cho cả
hai — riêng T1547.001 được sửa lại ở K5) — hạn chế của thiết kế "mẫu chuỗi
trước, dấu vết sau", không phải do thiếu dấu vết.

## 4.3. Hạn chế

- **Điểm nghẽn là bước so khớp chuỗi, không phải SLM:** 17/22 phiên bỏ sót
  trên bộ thử dừng ngay ở bước 2 vì không ứng viên nào đạt ngưỡng 0,5 —
  mất trắng T1021.001, T1136.001, T1547.001 (và 3/4 phiên T1105). SLM chỉ
  được gọi sau bước 3 nên không cứu được phiên nào trong số này, vì mẫu
  chuỗi học từ rất ít dữ liệu (ví dụ T1136.001 chỉ 3 chuỗi từ 1 file).
- **Dấu vết T1059.001 (PowerShell) quá rộng:** chỉ cần `-NoProfile`/`-nop`
  là khớp, dù dòng lệnh thật chỉ truy vấn thông tin máy (bản quyền Windows,
  RAM qua WMI/CIM) — nguồn gây toàn bộ 5 phiên báo nhầm trên máy lạ thứ hai.
- **Bộ thử không hoàn toàn "chưa thấy":** đã đo ở tuần 5–6 với cấu hình cũ,
  nên nhóm biết trước nhiều phiên bỏ sót/báo nhầm trước khi khóa cấu hình;
  dữ liệu thật sự chưa ai xem trước khi đo chỉ có log máy lạ thứ hai.
- **Mẫu thử nhỏ:** chỉ 29 phiên tấn công từ 19 file, nên khoảng tin cậy 95%
  còn rộng (recall 7/29: 12–42%), chênh lệch 1–2 phiên giữa các chế độ
  chưa có nhiều ý nghĩa thống kê.
- **Chi phí lớn so với mức cải thiện:** mỗi phiên hỏi SLM tốn 2–2,7 phút
  trên CPU so với 0,35 giây/phiên khi không dùng SLM.
- **Các hạn chế khác:** ký hiệu hành vi chưa phân biệt thao tác ghi/xóa
  registry; vòng lặp điều tra mỗi phiên chỉ kết luận một kỹ thuật dù phiên
  có thể chứa nhiều kỹ thuật nối tiếp, và câu giải thích cảnh báo do SLM
  viết đôi khi còn sai chi tiết nhỏ; dữ liệu fine-tune không có mẫu
  BÌNH_THƯỜNG nên mô hình có xu hướng chọn một kỹ thuật thay vì nhận ra
  hoạt động bình thường; T1070.001 và T1136.001 có rất ít dữ liệu huấn
  luyện; Event ID 4104 chưa được dùng làm dấu vết bắt buộc cho kỹ thuật
  nào; đề tài chỉ dừng ở 8 kỹ thuật tầng sâu, chưa bao quát các kỹ thuật
  Windows khác.

## 4.4. Hướng phát triển

- Giảm phụ thuộc cứng vào ngưỡng điểm ở bước 2: cho phép phiên điểm thấp
  nhưng đã đủ dấu vết vẫn đi tiếp tới bước 3–4, nhắm đúng điểm nghẽn ở mục
  4.3 (17/22 phiên bỏ sót).
- Thu hẹp dấu vết T1059.001 (chỉ tính khi kèm mã hóa, tải mã hoặc bypass
  chính sách, không chỉ `-NoProfile`) và dùng thêm Event ID 4104 làm một
  phần dấu vết thay vì chỉ dựa vào Event ID 1.
- Đưa điều kiện dấu vết vào ngay khuôn JSON của bước 4 (`ket_luan` chỉ cho
  chọn ứng viên đã đủ dấu vết), nhắm vào lỗi chính ở mục 4.2 và giảm lượt
  bị phí; cần đo lại trên bộ phát triển trước khi dùng, chưa đưa vào cấu
  hình đã khóa.
- Đổi ký hiệu hành vi để phân biệt ghi/xóa registry; cho phép một phiên kết
  luận nhiều kỹ thuật nối tiếp thay vì chỉ một.
- Thu thêm dữ liệu cho T1070.001, T1136.001 và mẫu BÌNH_THƯỜNG cho
  fine-tune; fine-tune nốt 3 mô hình còn lại để so sánh đủ cả 4 họ.
- Thu thêm log bình thường từ nhiều người dùng khác; nếu còn thời gian, mở
  rộng sang các kỹ thuật ATT&CK khác ngoài 8 kỹ thuật hiện tại.