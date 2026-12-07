# Chương 1. Tổng quan

## 1.1. Giới thiệu đề tài

### 1.1.1. Bối cảnh

Trong vận hành thực tế, kẻ tấn công ngày càng ít dùng mã độc tự viết mà tận
dụng chính các công cụ sẵn có của hệ điều hành Windows — `schtasks`,
PowerShell, hay đơn giản là một tài khoản hợp lệ đã bị lộ mật khẩu — để
thực hiện hành vi xâm nhập, duy trì quyền truy cập và di chuyển trong mạng.
Cách làm này gọi là "sống nhờ vào công cụ sẵn có" (living-off-the-land): do
thao tác nhìn giống hoạt động quản trị bình thường, các hệ thống cảnh báo
dựa trên luật cố định — vốn so khớp theo mẫu đã biết trước — thường bỏ sót.
Để phát hiện, chuyên viên của Trung tâm điều hành an ninh (Security
Operations Center — SOC) phải tự đặt giả thuyết dựa trên khung MITRE
ATT&CK, sau đó thủ công lọc log để kiểm tra giả thuyết đó có đúng không.
Quy trình này tốn nhiều thời gian và đòi hỏi người thực hiện có kinh nghiệm
phân tích log.

### 1.1.2. Ý tưởng của đề tài

Nhóm đặt vấn đề xây dựng một AI Agent thay con người thực hiện các bước
trên: tự đặt giả thuyết theo ATT&CK, tự chọn công cụ tra cứu log, và tự kết
luận có dựa trên bằng chứng. Vì các mô hình ngôn ngữ nhỏ (Small Language
Model — SLM, khoảng 3–4 tỷ tham số) có thể chạy trực tiếp trên máy thông qua
Ollama mà không cần GPU rời, agent có thể hoạt động cục bộ, log không phải
gửi ra dịch vụ bên ngoài — một yêu cầu quan trọng khi làm việc với dữ liệu
nhạy cảm như log hệ thống. Tuy nhiên mô hình ngôn ngữ nhỏ dễ suy luận sai
hoặc "ảo giác" (hallucination) hơn mô hình lớn, nên nhóm không lấy thẳng kết
luận của mô hình mà bắt buộc chương trình (không phải mô hình) phải kiểm
tra lại bằng chứng trong log trước khi chấp nhận bất kỳ kết luận nào.

## 1.2. Tình hình nghiên cứu và công cụ liên quan

### 1.2.1. Phát hiện dựa trên luật và SIEM

Hệ thống quản lý thông tin và sự kiện an ninh (Security Information and
Event Management — SIEM) là công cụ phổ biến nhất hiện nay để gom log từ
nhiều nguồn và cảnh báo theo luật. Hạn chế chung của cách tiếp cận này là
luật tĩnh: một luật chỉ bắt được hành vi đúng như nó được viết ra, nên vừa
dễ bỏ sót biến thể mới, vừa dễ báo nhầm khi hành vi hợp lệ trùng mẫu. Việc
viết và bảo trì luật cũng cần chuyên gia có kinh nghiệm.

Một hướng chuẩn hóa luật được cộng đồng an ninh mạng dùng rộng rãi là Sigma
— một định dạng luật phát hiện tổng quát, viết dưới dạng YAML, không gắn
với riêng một SIEM nào mà có thể chuyển đổi sang cú pháp truy vấn của nhiều
hệ thống khác nhau [1]. Hayabusa là công cụ mã nguồn mở của Yamato Security,
chạy các luật Sigma trực tiếp trên file log Windows (.evtx) để dựng dòng
thời gian sự kiện và cảnh báo, không cần triển khai SIEM đầy đủ [2]. Nhóm
dùng Hayabusa chạy bộ luật Sigma làm đường nền (baseline) để so sánh với
agent của mình ở Chương 3, vì đây là cách phát hiện dựa trên luật tiêu biểu
và sẵn có nhất cho log Windows.

### 1.2.2. Mô hình ngôn ngữ trong vận hành an ninh

Mô hình ngôn ngữ, cả lớn lẫn nhỏ, đang dần được dùng trong vận hành an ninh
theo nhiều cách khác nhau: trợ giúp viết truy vấn, tóm tắt cảnh báo, hoặc tự
động hóa một phần điều tra. Phần lớn công cụ phổ biến hiện nay dùng mô hình
lớn chạy qua dịch vụ đám mây, nơi dữ liệu log phải rời khỏi máy cục bộ, và
thường chưa đặt yêu cầu bắt buộc phải kiểm chứng lại kết luận của mô hình
bằng một cơ chế độc lập. Đề tài của nhóm thử một hướng khác: dùng mô hình
**nhỏ**, chạy cục bộ qua Ollama (phù hợp máy không có GPU rời), và bắt buộc
mọi kết luận của mô hình phải qua bước kiểm chứng bằng dấu vết log, do code
thực hiện độc lập với mô hình.

## 1.3. Nhiệm vụ đồ án

### 1.3.1. Tính cấp thiết

Như trình bày ở mục 1.1 và 1.2, khoảng cách giữa phát hiện dựa trên luật
(bỏ sót biến thể, cần chuyên gia viết luật) và phát hiện dựa trên mô hình
ngôn ngữ (thường thiếu kiểm chứng độc lập) cho thấy cần một cách tiếp cận
kết hợp cả hai: dùng mô hình nhỏ để linh hoạt suy luận theo ngữ cảnh, nhưng
vẫn giữ kiểm chứng chặt bằng luật và dấu vết bắt buộc.

### 1.3.2. Mục tiêu

Đồ án hướng tới 6 mục tiêu cụ thể:

1. Tìm hiểu khung MITRE ATT&CK và các sự kiện log Sysmon, PowerShell liên
   quan đến 8 kỹ thuật tấn công trong phạm vi đề tài.
2. Xây dựng bộ dữ liệu gồm log tấn công đã gán nhãn và log sử dụng bình
   thường.
3. Tự viết agent bằng Python, không dùng framework dựng sẵn, với các công cụ
   tra cứu: tìm sự kiện, tra lịch sử theo tài khoản hoặc máy, tra cứu kỹ
   thuật ATT&CK.
4. Xây dựng bước kiểm chứng: kết luận chỉ được chấp nhận khi log có dấu vết
   đúng với kỹ thuật đó.
5. Nối các phát hiện rời rạc thành chuỗi tấn công theo tài khoản, máy, tiến
   trình và thời gian.
6. So sánh 4 mô hình nhỏ thuộc 4 họ khác nhau, và so sánh kết quả trước/sau
   khi fine-tune.

### 1.3.3. Đối tượng và phạm vi nghiên cứu

**Đối tượng nghiên cứu:** log Sysmon (Microsoft-Windows-Sysmon/Operational)
và log PowerShell Script Block Logging (Event ID 4104) trên Windows 10/11;
các mô hình ngôn ngữ nhỏ khoảng 3–4 tỷ tham số chạy qua Ollama.

**Phạm vi nghiên cứu:** đề tài giới hạn ở 8 kỹ thuật MITRE ATT&CK, chọn theo
các giai đoạn của một chuỗi tấn công điển hình trên Windows, từ lúc xâm
nhập đến lúc xóa dấu vết:

| Giai đoạn | Kỹ thuật ATT&CK | Hành vi |
|---|---|---|
| Xâm nhập | T1105 Ingress Tool Transfer | Tải công cụ tấn công về máy |
| Thực thi | T1059.001 PowerShell | Chạy lệnh PowerShell ẩn, mã hóa |
| Bám trụ | T1053.005 Scheduled Task | Tạo tác vụ tự chạy chương trình |
| Bám trụ | T1547.001 Registry Run Keys | Thêm chương trình vào khóa Run để tự khởi động |
| Bám trụ | T1136.001 Create Account | Tạo tài khoản cục bộ mới |
| Đánh cắp đăng nhập | T1003.001 LSASS Memory | Đọc bộ nhớ LSASS để lấy thông tin đăng nhập |
| Lan rộng | T1021.001 Remote Desktop | Đăng nhập sang máy khác qua RDP |
| Xóa dấu vết | T1070.001 Clear Event Logs | Xóa log Windows |

Đề tài chỉ làm trên log Windows (không làm với log cloud, Linux hay lưu
lượng mạng); agent chỉ đọc log và xuất báo cáo, không tự động xử lý hay
ngăn chặn tấn công.

### 1.3.4. Ý nghĩa khoa học và thực tiễn

**Về mặt khoa học:** đồ án góp phần làm rõ khả năng và giới hạn của mô hình
ngôn ngữ nhỏ khi dùng làm công cụ suy luận trong một vòng lặp điều tra có
kiểm chứng bằng bằng chứng bắt buộc, thay vì để mô hình tự quyết định đúng
sai. Đây là câu hỏi cụ thể mà kết quả thực nghiệm ở Chương 3 sẽ trả lời.

**Về mặt thực tiễn:** agent chạy cục bộ, không cần gửi log ra ngoài và
không cần hạ tầng GPU lớn, phù hợp với các tổ chức quy mô nhỏ không đủ
nguồn lực triển khai SIEM đầy đủ hoặc không muốn dữ liệu log rời khỏi mạng
nội bộ. Cách tổ chức mã nguồn, dữ liệu và quy trình đánh giá của đồ án cũng
có thể dùng làm nền để mở rộng thêm kỹ thuật ATT&CK hoặc thử mô hình khác
trong tương lai.

## 1.4. Cấu trúc đồ án

Báo cáo gồm 4 chương. Chương 1 (chương này) giới thiệu đề tài, tình hình
nghiên cứu liên quan, và nhiệm vụ đồ án. Chương 2 trình bày cơ sở lý thuyết:
Sysmon và các Event ID dùng trong đề tài, khung MITRE ATT&CK, mô hình ngôn
ngữ nhỏ và Ollama, quy trình 6 bước của agent, kỹ thuật fine-tune
LoRA/QLoRA, phương pháp và dữ liệu thực nghiệm. Chương 3 trình bày thiết kế
hệ thống, cài đặt, và toàn bộ kết quả thực nghiệm: so sánh 4 mô hình, kết
quả trước/sau fine-tune, kết quả đo cuối so với Sigma/Hayabusa trên bộ thử
khóa cấu hình, đo trên máy lạ, và theo dõi trực tiếp. Chương 4 tổng kết kết
quả đạt được, trả lời câu hỏi nghiên cứu cốt lõi của đề tài, nêu hạn chế và
hướng phát triển.

## Tài liệu tham khảo dùng trong chương này

[1] SigmaHQ, "Sigma — Generic Signature Format for SIEM Systems,"
    GitHub repository. [Online]. Available:
    https://github.com/SigmaHQ/sigma

[2] Yamato Security, "Hayabusa — Windows event log fast forensics
    timeline generator and threat hunting tool," GitHub repository.
    [Online]. Available: https://github.com/Yamato-Security/hayabusa