# Chương 4. Kết luận và kiến nghị

## 4.1. Kết quả đạt được

So với 6 mục tiêu đề ra ở Chương 1 (mục 1.3.2):

1. **Tìm hiểu khung MITRE ATT&CK và các sự kiện log liên quan 8 kỹ thuật** —
   hoàn thành (Chương 2, mục 2.1–2.2).
2. **Xây dựng bộ dữ liệu log tấn công có nhãn và log bình thường** — hoàn
   thành (Chương 2, mục 2.6); bộ thử cố định đã khóa cấu hình và đo chính
   thức ở tuần 8.
3. **Tự viết agent bằng Python, không dùng framework dựng sẵn** — hoàn
   thành: toàn bộ 6 bước (Chương 2, mục 2.5) và các công cụ điều tra đều
   tự viết, gọi thẳng Ollama.
4. **Xây dựng bước kiểm chứng bắt buộc bằng dấu vết log** — hoàn thành
   (bước 5, Chương 2 mục 2.5.2): không kết luận nào được chấp nhận nếu
   thiếu dấu vết hoặc bằng chứng không có thật trong log.
5. **Nối các phát hiện rời rạc thành chuỗi tấn công** — đã xây dựng
   (`src/chuoi_tan_cong.py`) và thử nghiệm bước đầu trên một log tấn công
   nhiều giai đoạn; kết quả định lượng cụ thể trình bày ở Chương 3.
6. **So sánh 4 mô hình nhỏ thuộc 4 họ khác nhau, trước/sau fine-tune** —
   **đang thực hiện**: tính đến thời điểm viết chương này, nhóm mới chạy
   thật và fine-tune đầy đủ cho 1 trong 4 mô hình dự kiến (phi4-mini); kết
   quả so sánh 3 mô hình còn lại chưa có, sẽ bổ sung khi hoàn tất.

Như vậy 4/6 mục tiêu đã hoàn thành đầy đủ, 1 mục tiêu hoàn thành ở mức thử
nghiệm bước đầu, 1 mục tiêu đang thực hiện.

## 4.2. Trả lời câu hỏi nghiên cứu cốt lõi

Câu hỏi cốt lõi của đồ án (Chương 2, mục 2.5.4; cũng là lý do bỏ hướng tầng
rộng từ tuần 4): **SLM có giúp agent phát hiện tốt hơn so với chỉ dùng luật
+ dấu vết bắt buộc (không có SLM) hay không?**

Trên bộ phát triển (dữ liệu dùng trong lúc chỉnh code, không phải bộ thử
chính thức), ba cách so sánh cho kết quả:

| Cách phát hiện | F1 |
|---|---|
| Luật + dấu vết bắt buộc (không SLM) | 0,558 |
| Vòng lặp với SLM gốc (phi4-mini, chưa fine-tune) | 0,537 |
| Vòng lặp với SLM sau fine-tune (D2) | 0,585 |

SLM gốc (chưa fine-tune) **chưa** giúp agent tốt hơn luật + dấu vết đơn
thuần (0,537 so với 0,558) — mô hình nhỏ chưa qua huấn luyện thêm còn phí
lượt và suy luận chưa ổn định. Sau khi fine-tune, SLM mới nhỉnh hơn một
chút so với luật + dấu vết (0,585 so với 0,558); ở chế độ hỏi một lần
(không qua vòng lặp điều tra), fine-tune cải thiện F1 rõ rệt hơn, từ 0,080
lên 0,571.

Trả lời ngắn gọn: **có, nhưng chỉ sau khi fine-tune, và mức cải thiện còn
nhỏ** — trên dữ liệu và cấu hình hiện tại, SLM nhỏ chạy cục bộ chưa cho
thấy lợi thế rõ rệt so với cách tiếp cận luật + dấu vết đơn giản hơn nhiều
và không cần phần cứng GPU để huấn luyện. Kết quả đo cuối trên bộ thử cố
định, máy lạ (số liệu chính thức để báo cáo hiệu năng) và so sánh với
Sigma/Hayabusa trình bày đầy đủ ở Chương 3.

## 4.3. Hạn chế

- Hai ngưỡng quan trọng — 300 giây để tách phiên, 0,5 điểm để qua bước so
  khớp chuỗi — đều chọn từ tuần 2, chưa thử nghiệm có hệ thống các giá trị
  khác.
- Ký hiệu hành vi (`SUA_REGISTRY`...) không phân biệt thao tác ghi và xóa;
  bước kiểm chứng đã chặn được một số trường hợp sai cụ thể (xóa giá trị
  khóa Run), nhưng bước so khớp chuỗi vẫn chấm điểm cao nhầm cho các thao
  tác xóa cùng loại — muốn sửa dứt điểm phải đổi ký hiệu và train lại mẫu
  chuỗi.
- Vòng lặp điều tra với SLM còn phí lượt (gọi lặp một hành động một lần rồi
  mới bị khóa), mỗi phiên hiện chỉ kết luận một kỹ thuật dù phiên có thể
  chứa nhiều kỹ thuật nối tiếp, và câu giải thích cảnh báo do SLM viết đôi
  khi còn sai chi tiết nhỏ.
- Dữ liệu fine-tune không có mẫu BÌNH_THƯỜNG (log không chứa tấn công
  nhưng đủ dấu vết), nên mô hình sau fine-tune vẫn có xu hướng chọn kỹ
  thuật ngay cả trên một số phiên bình thường.
- Hai kỹ thuật T1070.001 và T1136.001 có rất ít dữ liệu huấn luyện (2–3
  chuỗi mỗi kỹ thuật), nên số đo liên quan đến hai kỹ thuật này chưa đáng
  tin cậy.
- Ký hiệu hành vi chỉ mang tên hành động và tên tiến trình/tài nguyên,
  không mang nội dung dòng lệnh đầy đủ — hai lệnh khác nhau nhưng cùng
  loại hành động, cùng tên tiến trình có thể không phân biệt được.
- Lớp "bình thường" hiện học chủ yếu từ log của một thành viên nhóm; log
  của một thành viên khác đã dùng để chỉnh dấu vết bắt buộc nên không còn
  là dữ liệu "mù" khi đo báo nhầm trên máy đó.
- Bộ phát triển dựng bằng Atomic Red Team có đặc điểm khác với tấn công
  thật (tiến trình con tự động sinh thêm, một số kịch bản bị Windows
  Defender chặn), nên chỉ dùng để chỉnh code, không dùng để báo cáo hiệu
  năng chính thức.
- Đề tài chỉ dừng ở 8 kỹ thuật tầng sâu có dấu vết bắt buộc (hướng tầng
  rộng 144 kỹ thuật đã bỏ từ tuần 4), nên chưa bao quát các kỹ thuật Windows
  khác ngoài phạm vi.

## 4.4. Hướng phát triển

- Thử nghiệm có hệ thống các giá trị khác của ngưỡng tách phiên (300 giây)
  và ngưỡng so khớp chuỗi (0,5) thay vì giữ nguyên giá trị chọn từ tuần 2.
- Đổi ký hiệu hành vi để phân biệt thao tác ghi/xóa registry, và các loại
  thao tác khác hiện đang gộp chung, rồi train lại mẫu chuỗi.
- Thu thêm dữ liệu huấn luyện cho hai kỹ thuật T1070.001 và T1136.001.
- Bổ sung mẫu BÌNH_THƯỜNG vào dữ liệu fine-tune, để giảm xu hướng mô hình
  chọn kỹ thuật trên phiên không có tấn công.
- Giảm phí lượt của vòng lặp điều tra (ví dụ nhớ lại kết quả công cụ đã
  gọi trong cùng phiên) và cho phép một phiên kết luận nhiều kỹ thuật nối
  tiếp thay vì chỉ một.
- Hoàn tất so sánh đủ 4 mô hình thuộc 4 họ khác nhau (mục tiêu 6), cả
  trước và sau fine-tune.
- Thu thêm log bình thường từ nhiều máy/người dùng khác nhau để lớp "bình
  thường" không phụ thuộc vào thói quen của một người.
- Nếu còn thời gian và nguồn lực, cân nhắc mở rộng phạm vi sang các kỹ
  thuật MITRE ATT&CK khác ngoài 8 kỹ thuật hiện tại, sau khi đã có dấu vết
  bắt buộc và dữ liệu huấn luyện đủ tin cậy cho từng kỹ thuật mới.