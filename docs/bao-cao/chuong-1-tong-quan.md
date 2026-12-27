# Chương 1. Tổng quan

## 1.1. Giới thiệu đề tài

### 1.1.1. Bối cảnh

Trong vận hành thực tế, kẻ tấn công ngày càng ít dùng mã độc tự viết mà tận
dụng chính các công cụ sẵn có của hệ điều hành Windows - `schtasks`,
PowerShell, hay đơn giản là một tài khoản hợp lệ đã bị lộ mật khẩu - để
thực hiện hành vi xâm nhập, duy trì quyền truy cập và di chuyển trong mạng.
Cách làm này được cộng đồng an ninh mạng gọi là "sống nhờ vào công cụ sẵn
có" (living-off-the-land); dự án LOLBAS tổng hợp một danh sách công khai
các tiến trình, script và thư viện hợp lệ của Windows có thể bị lợi dụng
theo cách này [9]. Do thao tác nhìn giống hoạt
động quản trị bình thường, các hệ thống cảnh báo dựa trên luật cố định -
vốn so khớp theo mẫu đã biết trước - thường bỏ sót. Trong phạm vi 8 kỹ
thuật của đề tài (mục 1.3.3), nhiều hành vi cũng dùng tiến trình hệ thống
hợp lệ theo đúng tinh thần living-off-the-land - ví dụ `certutil.exe` hay
`bitsadmin.exe` để tải công cụ (T1105), `schtasks.exe` để tạo tác vụ hẹn
giờ (T1053.005) - đều là các tiến trình có tên trong danh sách LOLBAS [9].

Để phát hiện, chuyên viên của SOC cần một khung tham chiếu chung để đặt giả thuyết
về hành vi tấn công. MITRE ATT&CK là khung tri thức công khai, mô tả các
chiến thuật (tactic, tức giai đoạn tấn công) và kỹ thuật (technique, cách
thực hiện cụ thể) mà kẻ tấn công thường dùng, được xây dựng từ quan sát các
cuộc tấn công thật [11]. Theo nhóm phát triển khung này,
ATT&CK ra đời nhằm tạo một ngôn ngữ chung, cụ thể ở mức hành vi quan sát
được, để các đội phòng thủ có thể trao đổi và so sánh khả năng phát hiện
với nhau [18]. Với một hệ thống cảnh báo thông thường,
chuyên viên SOC phải tự chọn kỹ thuật trong ATT&CK phù hợp với dấu hiệu
đang thấy, rồi thủ công lọc log để kiểm tra giả thuyết đó có đúng không.
Quy trình này tốn nhiều thời gian và đòi hỏi người thực hiện có kinh nghiệm
phân tích log.

### 1.1.2. Ý tưởng của đề tài

Nhóm đặt vấn đề xây dựng một AI Agent hỗ trợ con người thực hiện các bước
trên. Trong thiết kế của nhóm, các kỹ thuật ATT&CK nghi ngờ (ứng viên) không
do mô hình ngôn ngữ tự nghĩ ra, mà do chương trình Python tính toán trực
tiếp: so khớp chuỗi hành vi của một phiên làm việc với các mẫu đã học từ log
tấn công, rồi tra cứu dấu vết bắt buộc trong log bằng DuckDB. Mô hình ngôn ngữ nhỏ (SLM, khoảng 3-4 tỷ tham số) chỉ tham gia ở
bước điều tra sâu hơn: chọn công cụ tra cứu thêm thông tin xung quanh ứng
viên mà chương trình đã xác định, để tăng hoặc giảm độ tin cậy trước khi đi
đến kết luận. Vì SLM có thể chạy trực tiếp trên máy thông qua Ollama [13] mà không cần GPU rời, agent có thể hoạt động cục bộ, log
không phải gửi ra dịch vụ bên ngoài - một yêu cầu quan trọng khi làm việc
với dữ liệu nhạy cảm như log hệ thống. Tuy nhiên SLM dễ suy
luận sai hoặc "ảo giác" hơn mô hình lớn, nên nhóm không lấy
thẳng kết luận của mô hình mà bắt buộc chương trình (không phải mô hình)
phải kiểm tra lại bằng chứng trong log trước khi chấp nhận bất kỳ kết luận
nào.

## 1.2. Tình hình nghiên cứu và công cụ liên quan

### 1.2.1. Phát hiện dựa trên luật và SIEM

SIEM là công cụ phổ biến nhất hiện nay để gom log từ
nhiều nguồn và cảnh báo theo luật. Hạn chế chung của cách tiếp cận này là
luật tĩnh: một luật chỉ bắt được hành vi đúng như nó được viết ra, nên vừa
dễ bỏ sót biến thể mới, vừa dễ báo nhầm khi hành vi hợp lệ trùng mẫu. Việc
viết và bảo trì luật cũng cần chuyên gia có kinh nghiệm, và mỗi SIEM thường
có cú pháp truy vấn riêng, khiến luật viết cho hệ thống này khó mang sang
hệ thống khác.

Một hướng chuẩn hóa luật được cộng đồng an ninh mạng dùng rộng rãi là Sigma -
một định dạng luật phát hiện tổng quát, viết dưới dạng YAML, không gắn
với riêng một SIEM nào mà có thể chuyển đổi sang cú pháp truy vấn của nhiều
hệ thống khác nhau [15]. Hayabusa là công cụ mã nguồn mở
của Yamato Security, chạy các luật Sigma trực tiếp trên file log Windows
(.evtx) để dựng dòng thời gian sự kiện và cảnh báo, không cần triển khai
SIEM đầy đủ [20]. Nhóm dùng Hayabusa chạy bộ
luật Sigma làm đường nền (baseline) để so sánh với agent của mình ở
Chương 3, vì đây là cách phát hiện dựa trên luật tiêu biểu và sẵn có nhất cho log
Windows.

### 1.2.2. Phát hiện bất thường trên log và mô hình ngôn ngữ

Hướng thứ hai không viết luật mà học từ log. DeepLog coi log như một chuỗi ký hiệu, dùng mạng LSTM học thứ tự bình thường rồi báo khi sự kiện tiếp theo lệch khỏi dự đoán [4]. Đề tài giữ ý tưởng xem log là chuỗi có thứ tự, nhưng học từ chuỗi tấn công có nhãn để chỉ ra được mã kỹ thuật, không chỉ báo là bất thường.

Với mô hình ngôn ngữ, một khảo sát về ứng dụng trong SOC ghi nhận các mô hình lớn đang được dùng để phân tích log và phân loại cảnh báo, đồng thời coi việc mô hình trả lời sai nhưng nghe hợp lý (ảo giác) là hạn chế đã biết [7]. Một nghiên cứu theo dõi 45 chuyên viên SOC trong 10 tháng cho thấy họ dùng GPT-4 như công cụ hỗ trợ suy nghĩ và luôn tự giữ quyết định cuối cùng [16]. Cadet và cộng sự ghép truy vấn log theo ATT&CK với RAG để dựng lại sự cố; mô hình tốt nhất tìm đủ hạ tầng tấn công ở cả bốn kịch bản mã độc, nhưng phần lớn mô hình được thử là mô hình lớn trên đám mây [2].

Ba công trình gần đề tài nhất dùng SLM hoặc log Windows. Niloy và cộng sự thu log Sysmon, mạng và trình duyệt trên Windows, gán nhãn 53 kỹ thuật ATT&CK rồi fine-tune ba SLM bằng LoRA; Phi-4-mini cho kết quả tốt nhất, nhưng chỉ đúng mã kỹ thuật ở 41,6% mẫu [12]. Guo và Farooque thử Phi-4-mini trên log mạng: bản gốc gần như không nhận ra tấn công, bản fine-tune có F1 là 45,89%, còn khi thêm bộ nhớ truy xuất thì F1 lên 69,59% [6]. Uetz và cộng sự chỉ ra gần một nửa số luật Sigma được khảo sát cho sự kiện tạo tiến trình trên Windows có thể bị né dễ dàng [19]. Bảng 1.1 so các công trình này với đề tài.

*Bảng 1.1. So sánh các công trình gần với đề tài*

| Công trình | Dữ liệu | Mô hình | Kiểm tra câu trả lời của mô hình |
|---|---|---|---|
| Du và cộng sự [4] | Log hệ thống phân tán | LSTM | Không dùng mô hình ngôn ngữ |
| Uetz và cộng sự [19] | Sự kiện SIEM của doanh nghiệp, luật Sigma | Học máy (AMIDES) | Gắn cảnh báo với luật bị né |
| Cadet và cộng sự [2] | Log mạng, Active Directory | Mô hình lớn, có RAG | Người đối chiếu với đáp án |
| Guo và Farooque [6] | UNSW-NB15 (log mạng) | Phi-4-mini | Điểm tin cậy tính theo Bayes |
| Niloy và cộng sự [12] | Sysmon, mạng, trình duyệt | 3 SLM, có fine-tune | So với nhãn khi đánh giá |
| Đề tài này | Sysmon, PowerShell 4104 | 4 SLM, fine-tune 1 | Python đối chiếu từng dòng log trước khi nhận |

Trong phạm vi các công trình ở Bảng 1.1, phần còn thiếu là một bước kiểm chứng tự động, bắt buộc, đối chiếu câu trả lời của SLM với chính dòng log làm bằng chứng. Đề tài thử lấp phần này: SLM chạy cục bộ và mọi kết luận phải qua bước kiểm chứng do Python thực hiện. Danh sách trên chưa phải một khảo sát đầy đủ, nên nhóm không khẳng định chưa ai làm hướng này.

### 1.2.3. Agent gọi công cụ và hạn chế dữ liệu công khai

Theo khảo sát của Habibzadeh và cộng sự [7], trong ngữ cảnh SOC, một "agent"
được hiểu là mô hình ngôn ngữ được trang bị thêm công cụ bên ngoài để thực
hiện các tác vụ phức tạp, đóng vai trò điều phối nhiều bước thay vì chỉ trả
lời một câu hỏi đơn lẻ; khảo sát cũng ghi nhận các mô hình họ GPT được dùng
nhiều một phần nhờ khả năng kết hợp tốt với RAG và hệ nhiều agent. Cùng khảo sát này cũng chỉ ra một trở ngại ảnh
hưởng trực tiếp tới đề tài: do lo ngại về bảo mật và tính nhạy cảm của dữ liệu
an ninh, nhiều tổ chức không công bố dữ liệu log hay sự cố thật của mình,
khiến nguồn dữ liệu công khai cho lĩnh vực này còn khan hiếm. Với đề tài này,
dữ liệu tấn công có nhãn vẫn lấy được từ các bộ công khai (Splunk Attack Data
[17], EVTX-ATTACK-SAMPLES [1]), nhưng đó là log mô phỏng trong môi trường lab,
và nhóm không tìm được bộ log bình thường công khai phù hợp để đo báo nhầm; vì
vậy nhóm tự tạo thêm bộ phát triển trên máy ảo DACN-LAB và tự thu log bình
thường trên máy thành viên (Chương 2, mục 2.6). Tính nhạy cảm của log cũng là
một lý do để chọn agent chạy cục bộ bằng SLM qua Ollama thay vì gửi log ra một
dịch vụ mô hình lớn bên ngoài (mục 1.1.2).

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
3. Xây dựng agent bằng Python, không dùng framework dựng sẵn, cùng các công cụ tra cứu log và tri thức ATT&CK cần thiết cho việc điều tra.
4. Xây dựng bước kiểm chứng: kết luận chỉ được chấp nhận khi log có dấu vết
   đúng với kỹ thuật đó.
5. Nối các phát hiện rời rạc thành chuỗi tấn công theo tài khoản, máy, tiến
   trình và thời gian.
6. So sánh 4 SLM thuộc 4 họ khác nhau, và so sánh kết quả trước và sau khi fine-tune.

**Câu hỏi nghiên cứu.** Câu hỏi ban đầu của đề tài là SLM có giúp phát hiện tốt hơn so với chỉ dùng luật và dấu vết hay không. Trong thiết kế đã chọn, SLM chỉ được gọi khi luật đã tìm ra ứng viên đủ dấu vết, nên SLM không có cơ hội bắt thêm phiên nào. Vì vậy câu hỏi mà thực nghiệm của đề tài trả lời được hẹp hơn: **với các phiên luật đã nghi ngờ, SLM có giúp bớt báo nhầm mà không làm mất phiên tấn công thật hay không?**

### 1.3.3. Đối tượng và phạm vi nghiên cứu

**Đối tượng nghiên cứu:** log Sysmon (Microsoft-Windows-Sysmon/Operational) [10] và log PowerShell Script Block Logging (Event ID
4104) trên Windows 10/11; các SLM khoảng 3-4 tỷ tham số
chạy qua Ollama [13].

**Phạm vi nghiên cứu:** đề tài giới hạn ở 8 kỹ thuật MITRE ATT&CK, chọn theo
các giai đoạn của một chuỗi tấn công điển hình trên Windows, từ lúc xâm
nhập đến lúc xóa dấu vết (Bảng 1.2):

*Bảng 1.2. Tám kỹ thuật ATT&CK trong phạm vi đề tài*

| Giai đoạn | Kỹ thuật ATT&CK | Hành vi |
|---|---|---|
| Đưa công cụ vào máy | T1105 Ingress Tool Transfer | Tải công cụ tấn công về máy |
| Thực thi | T1059.001 PowerShell | Chạy lệnh PowerShell ẩn, mã hóa |
| Bám trụ | T1053.005 Scheduled Task | Tạo tác vụ tự chạy chương trình |
| Bám trụ | T1547.001 Registry Run Keys | Thêm chương trình vào khóa Run để tự khởi động |
| Bám trụ | T1136.001 Create Account | Tạo tài khoản cục bộ mới |
| Đánh cắp đăng nhập | T1003.001 LSASS Memory | Đọc bộ nhớ LSASS để lấy thông tin đăng nhập |
| Lan rộng | T1021.001 Remote Desktop | Đăng nhập sang máy khác qua RDP |
| Xóa dấu vết | T1070.001 Clear Event Logs | Xóa log Windows |

Tám kỹ thuật này nối nhau thành một chuỗi tấn công điển hình trên Windows. Việc chọn theo chuỗi giai đoạn như vậy giúp đề tài
có dữ liệu để thử nghiệm bước nối chuỗi tấn công (mục 1.3.2, mục tiêu 5)
chứ không chỉ phát hiện từng sự kiện rời rạc.

Đề tài chỉ làm trên log Windows (không làm với log cloud, Linux hay lưu
lượng mạng); agent chỉ đọc log và xuất báo cáo, không tự động xử lý hay
ngăn chặn tấn công.

### 1.3.4. Ý nghĩa khoa học và thực tiễn

**Về mặt khoa học:** đồ án góp phần làm rõ khả năng và giới hạn của mô hình
ngôn ngữ nhỏ khi dùng làm công cụ suy luận trong một vòng lặp điều tra có
kiểm chứng bằng bằng chứng bắt buộc, thay vì để mô hình tự quyết định đúng sai.

**Về mặt thực tiễn:** đồ án hướng tới một agent chạy cục bộ, không cần gửi
log ra ngoài và không cần hạ tầng GPU lớn, phù hợp với các tổ chức quy mô
nhỏ không đủ nguồn lực triển khai SIEM đầy đủ hoặc không muốn dữ liệu log
rời khỏi mạng nội bộ. Kết quả ở Chương 3 cho thấy agent bỏ sót nhiều hơn Sigma và trên bộ thử chỉ bắt được hai trong tám kỹ thuật, nên chưa thay được công cụ dựa trên luật. Phần dùng được ngay là cách tổ chức vòng lặp điều tra có kiểm chứng và quy trình đánh giá.

## 1.4. Cấu trúc đồ án

Báo cáo gồm 4 chương. Chương 1 (chương này) giới thiệu đề tài, tình hình
nghiên cứu liên quan, và nhiệm vụ đồ án. Chương 2 trình bày cơ sở lý thuyết:
Sysmon và các Event ID dùng trong đề tài, khung MITRE ATT&CK, mô hình ngôn
ngữ nhỏ và Ollama, kỹ thuật fine-tune LoRA/QLoRA, phương pháp 6 bước của
agent, và dữ liệu thực nghiệm. Chương 3 trình bày thiết kế hệ thống, các bước dựng lại hệ thống, giao diện và kết quả thực nghiệm. Chương 4 tổng kết kết quả đạt được, trả lời câu hỏi nghiên cứu cốt lõi
của đề tài, nêu hạn chế và hướng phát triển.