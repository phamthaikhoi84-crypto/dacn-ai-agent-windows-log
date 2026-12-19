# Chương 1. Tổng quan

## 1.1. Giới thiệu đề tài

### 1.1.1. Bối cảnh

Trong vận hành thực tế, kẻ tấn công ngày càng ít dùng mã độc tự viết mà tận
dụng chính các công cụ sẵn có của hệ điều hành Windows — `schtasks`,
PowerShell, hay đơn giản là một tài khoản hợp lệ đã bị lộ mật khẩu — để
thực hiện hành vi xâm nhập, duy trì quyền truy cập và di chuyển trong mạng.
Cách làm này được cộng đồng an ninh mạng gọi là "sống nhờ vào công cụ sẵn
có" (living-off-the-land); dự án LOLBAS tổng hợp một danh sách công khai
các tiến trình, script và thư viện hợp lệ của Windows có thể bị lợi dụng
theo cách này (LOLBAS Project, truy cập 2026). Do thao tác nhìn giống hoạt
động quản trị bình thường, các hệ thống cảnh báo dựa trên luật cố định —
vốn so khớp theo mẫu đã biết trước — thường bỏ sót.

Để phát hiện, chuyên viên của Trung tâm điều hành an ninh (Security
Operations Center — SOC) cần một khung tham chiếu chung để đặt giả thuyết
về hành vi tấn công. MITRE ATT&CK là khung tri thức công khai, mô tả các
chiến thuật (tactic, tức giai đoạn tấn công) và kỹ thuật (technique, cách
thực hiện cụ thể) mà kẻ tấn công thường dùng, được xây dựng từ quan sát các
cuộc tấn công thật (MITRE, truy cập 2026). Theo nhóm phát triển khung này,
ATT&CK ra đời nhằm tạo một ngôn ngữ chung, cụ thể ở mức hành vi quan sát
được, để các đội phòng thủ có thể trao đổi và so sánh khả năng phát hiện
với nhau (Strom và cộng sự, 2018). Với một hệ thống cảnh báo thông thường,
chuyên viên SOC phải tự chọn kỹ thuật trong ATT&CK phù hợp với dấu hiệu
đang thấy, rồi thủ công lọc log để kiểm tra giả thuyết đó có đúng không.
Quy trình này tốn nhiều thời gian và đòi hỏi người thực hiện có kinh nghiệm
phân tích log.

### 1.1.2. Ý tưởng của đề tài

Nhóm đặt vấn đề xây dựng một AI Agent hỗ trợ con người thực hiện các bước
trên. Trong thiết kế của nhóm, các kỹ thuật ATT&CK nghi ngờ (ứng viên) không
do mô hình ngôn ngữ tự nghĩ ra, mà do chương trình Python tính toán trực
tiếp: so khớp chuỗi hành vi của một phiên làm việc với các mẫu đã học từ log
tấn công, rồi tra cứu dấu vết bắt buộc trong log bằng DuckDB. Mô hình ngôn
ngữ nhỏ (Small Language Model — SLM, khoảng 3–4 tỷ tham số) chỉ tham gia ở
bước điều tra sâu hơn: chọn công cụ tra cứu thêm thông tin xung quanh ứng
viên mà chương trình đã xác định, để tăng hoặc giảm độ tin cậy trước khi đi
đến kết luận. Vì SLM có thể chạy trực tiếp trên máy thông qua Ollama (Ollama,
truy cập 2026) mà không cần GPU rời, agent có thể hoạt động cục bộ, log
không phải gửi ra dịch vụ bên ngoài — một yêu cầu quan trọng khi làm việc
với dữ liệu nhạy cảm như log hệ thống. Tuy nhiên mô hình ngôn ngữ nhỏ dễ suy
luận sai hoặc "ảo giác" (hallucination) hơn mô hình lớn, nên nhóm không lấy
thẳng kết luận của mô hình mà bắt buộc chương trình (không phải mô hình)
phải kiểm tra lại bằng chứng trong log trước khi chấp nhận bất kỳ kết luận
nào.

## 1.2. Tình hình nghiên cứu và công cụ liên quan

### 1.2.1. Phát hiện dựa trên luật và SIEM

Hệ thống quản lý thông tin và sự kiện an ninh (Security Information and
Event Management — SIEM) là công cụ phổ biến nhất hiện nay để gom log từ
nhiều nguồn và cảnh báo theo luật. Hạn chế chung của cách tiếp cận này là
luật tĩnh: một luật chỉ bắt được hành vi đúng như nó được viết ra, nên vừa
dễ bỏ sót biến thể mới, vừa dễ báo nhầm khi hành vi hợp lệ trùng mẫu. Việc
viết và bảo trì luật cũng cần chuyên gia có kinh nghiệm, và mỗi SIEM thường
có cú pháp truy vấn riêng, khiến luật viết cho hệ thống này khó mang sang
hệ thống khác.

Một hướng chuẩn hóa luật được cộng đồng an ninh mạng dùng rộng rãi là Sigma
— một định dạng luật phát hiện tổng quát, viết dưới dạng YAML, không gắn
với riêng một SIEM nào mà có thể chuyển đổi sang cú pháp truy vấn của nhiều
hệ thống khác nhau (SigmaHQ, truy cập 2026). Hayabusa là công cụ mã nguồn mở
của Yamato Security, chạy các luật Sigma trực tiếp trên file log Windows
(.evtx) để dựng dòng thời gian sự kiện và cảnh báo, không cần triển khai
SIEM đầy đủ (Yamato Security, truy cập 2026). Nhóm dùng Hayabusa chạy bộ
luật Sigma làm đường nền (baseline) để so sánh với agent của mình ở Chương
3, vì đây là cách phát hiện dựa trên luật tiêu biểu và sẵn có nhất cho log
Windows.

### 1.2.2. Mô hình ngôn ngữ trong vận hành an ninh

Một khảo sát gần đây về ứng dụng mô hình ngôn ngữ lớn trong SOC ghi nhận
các mô hình này đang được dùng hỗ trợ phân tích log, phát hiện bất thường
và phân loại cảnh báo; trong đó hai họ mô hình được dùng nhiều nhất là BERT
và GPT — BERT nhờ khả năng phân loại dựa trên hiểu ngữ cảnh hai chiều, còn
GPT (phần lớn chỉ truy cập được qua API trả phí của nhà cung cấp đám mây)
nhờ khả năng học trong ngữ cảnh (in-context learning) và dễ kết hợp với kỹ
thuật truy xuất tăng cường (RAG) hay agent. Khảo sát này cũng xem hiện
tượng mô hình trả lời sai nhưng nghe hợp lý (hallucination) là một hạn chế
đã biết, và RAG là một hướng giảm thiểu đang được nghiên cứu (Habibzadeh và
cộng sự, 2025). Một nghiên cứu thực nghiệm khác, theo dõi 3.090 câu hỏi của
45 chuyên viên tại một công ty giám sát an ninh thuê ngoài gửi cho một mô
hình GPT-4 nội bộ trong 10 tháng, ghi nhận mô hình được dùng như công cụ hỗ
trợ suy nghĩ cho các việc ở mức thấp (tra cứu lệnh, viết lại văn bản),
chuyên viên luôn tự giữ quyết định cuối cùng; nhóm nghiên cứu tự nhận ở
phần hạn chế là không có số đo khách quan về hiệu năng, trong đó có độ
chính xác câu trả lời của mô hình (Singh và cộng sự, 2025).

Hai nghiên cứu được trình bày cho thấy một số hướng ứng dụng mô hình ngôn ngữ trong SOC hiện nay: hỗ trợ chuyên viên phân tích và xử lý thông tin, thường thông qua mô hình lớn. Tuy nhiên, trong phạm vi các nghiên cứu được khảo sát, việc kiểm tra lại câu trả lời của mô hình chưa được trình bày như một cơ chế bắt buộc, tự động và độc lập với mô hình. Đề tài của nhóm thử một hướng khác: sử dụng mô hình ngôn ngữ nhỏ (SLM), chạy cục bộ, kết hợp bước kiểm chứng tự động bằng dấu vết log do chương trình thực hiện độc lập với mô hình.


## 1.3. Nhiệm vụ đồ án

### 1.3.1. Tính cấp thiết

Mục 1.1 và 1.2 cho thấy hai hướng đang tồn tại song song nhưng chưa kết
hợp: phát hiện dựa trên luật (như Sigma/Hayabusa) minh bạch, chạy nhanh,
nhưng cứng nhắc và cần chuyên gia duy trì; phát hiện dựa trên mô hình ngôn
ngữ linh hoạt hơn nhưng phần lớn dùng mô hình lớn qua đám mây và thiếu bước
kiểm chứng tự động. Với một nhóm nhỏ không có ngân sách triển khai SIEM
thương mại hay gọi API mô hình lớn liên tục, và với yêu cầu không gửi log
ra ngoài, cần một cách tiếp cận vừa tận dụng được khả năng suy luận theo
ngữ cảnh của mô hình ngôn ngữ, vừa giữ được tính minh bạch, có thể kiểm
chứng của phát hiện dựa trên luật. Đây là lý do nhóm chọn xây dựng agent
dùng SLM chạy cục bộ, kết hợp bước kiểm chứng bằng dấu vết bắt buộc.

### 1.3.2. Mục tiêu

Đồ án hướng tới 6 mục tiêu cụ thể:

1. Tìm hiểu khung MITRE ATT&CK và các sự kiện log Sysmon, PowerShell liên
   quan đến 8 kỹ thuật tấn công trong phạm vi đề tài.
2. Xây dựng bộ dữ liệu gồm log tấn công đã gán nhãn và log sử dụng bình
   thường.
3. Tự viết agent bằng Python, không dùng framework dựng sẵn, cùng các công
   cụ tra cứu log và tri thức ATT&CK cần thiết cho việc điều tra.
4. Xây dựng bước kiểm chứng: kết luận chỉ được chấp nhận khi log có dấu vết
   đúng với kỹ thuật đó.
5. Nối các phát hiện rời rạc thành chuỗi tấn công theo tài khoản, máy, tiến
   trình và thời gian.
6. So sánh 4 mô hình ngôn ngữ nhỏ thuộc 4 họ khác nhau và thực nghiệm fine-tune
   một mô hình được lựa chọn để đánh giá kết quả trước/sau fine-tune.

### 1.3.3. Đối tượng và phạm vi nghiên cứu

**Đối tượng nghiên cứu:** log Sysmon (Microsoft-Windows-Sysmon/Operational) (Microsoft, truy cập 2026) và log PowerShell Script Block Logging (Event ID 4104) trên Windows 10/11; các mô hình ngôn ngữ nhỏ khoảng 3–4 tỷ tham số chạy qua Ollama (Ollama, truy cập 2026). Trong phạm vi triển khai hiện tại, Event ID 4104 được sử dụng bổ sung khi truy vấn log quanh sự kiện nghi vấn để hỗ trợ phân tích PowerShell, nhưng chưa được sử dụng làm dấu vết bắt buộc trong bộ kiểm chứng.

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

**Về mặt thực tiễn:** đồ án hướng tới một agent chạy cục bộ, không cần gửi
log ra ngoài và không cần hạ tầng GPU lớn, phù hợp với các tổ chức quy mô
nhỏ không đủ nguồn lực triển khai SIEM đầy đủ hoặc không muốn dữ liệu log
rời khỏi mạng nội bộ. Kết quả đo cuối ở Chương 3 cho thấy agent còn phát
hiện được ít kỹ thuật hơn Sigma/Hayabusa, nên đóng góp thực tiễn hiện tại
chủ yếu nằm ở việc giảm số lần báo nhầm và ở cách tổ chức mã nguồn, dữ liệu,
quy trình đánh giá — có thể dùng làm nền để mở rộng thêm kỹ thuật ATT&CK
hoặc thử mô hình khác trong tương lai.

## 1.4. Cấu trúc đồ án

Báo cáo gồm 4 chương. Chương 1 (chương này) giới thiệu đề tài, tình hình
nghiên cứu liên quan, và nhiệm vụ đồ án. Chương 2 trình bày cơ sở lý thuyết:
Sysmon và các Event ID dùng trong đề tài, khung MITRE ATT&CK, mô hình ngôn
ngữ nhỏ và Ollama, kỹ thuật fine-tune LoRA/QLoRA, phương pháp 6 bước của
agent, và dữ liệu thực nghiệm. Chương 3 trình bày thiết kế hệ thống (gồm hồ
sơ thiết kế UML), giao diện, cài đặt, và toàn bộ kết quả thực nghiệm: so
sánh 4 mô hình, kết quả trước/sau fine-tune, kết quả đo cuối so với
Sigma/Hayabusa trên bộ thử khóa cấu hình, đo trên máy lạ, và theo dõi trực
tiếp. Chương 4 tổng kết kết quả đạt được, trả lời câu hỏi nghiên cứu cốt lõi
của đề tài, nêu hạn chế và hướng phát triển.

## Tài liệu tham khảo dùng trong chương này

Habibzadeh, A., Feyzi, F., & Atani, R. E. (2025). Large Language Models for
Security Operations Centers: A Comprehensive Survey. arXiv preprint
arXiv:2509.10858. https://arxiv.org/abs/2509.10858

LOLBAS Project (truy cập 2026). Living Off The Land Binaries, Scripts and
Libraries. https://github.com/LOLBAS-Project

Microsoft (truy cập 2026). Understanding Sysmon events.
https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events

MITRE (truy cập 2026). MITRE ATT&CK. https://attack.mitre.org

Ollama (truy cập 2026). Ollama Documentation. https://docs.ollama.com

SigmaHQ (truy cập 2026). Sigma — Generic Signature Format for SIEM Systems.
https://github.com/SigmaHQ/sigma

Singh, R., Tariq, S., Jalalvand, F., Chhetri, M. B., Nepal, S., Paris, C.,
& Lochner, M. (2025). LLMs in the SOC: An Empirical Study of Human-AI
Collaboration in Security Operations Centres. arXiv preprint
arXiv:2508.18947. https://arxiv.org/abs/2508.18947

Strom, B. E., Applebaum, A., Miller, D. P., Nickels, K. C., Pennington,
A. G., & Thomas, C. B. (2018). MITRE ATT&CK: Design and Philosophy.
https://www.mitre.org/sites/default/files/publications/pr-18-0944-11-mitre-attack-design-and-philosophy.pdf

Yamato Security (truy cập 2026). Hayabusa — Windows event log fast
forensics timeline generator and threat hunting tool.
https://github.com/Yamato-Security/hayabusa