# Chương 2. Cơ sở lý thuyết

## 2.1. Sysmon và các sự kiện log sử dụng

Sysmon (System Monitor) là một dịch vụ hệ thống của Microsoft, ghi lại chi
tiết các hoạt động trên Windows (tạo tiến trình, kết nối mạng, thay đổi
registry, tạo file...) vào kênh log
Microsoft-Windows-Sysmon/Operational, chi tiết hơn nhiều so với Event Viewer
mặc định (Microsoft, truy cập 2026). Mỗi loại hoạt động ứng với một Event
ID riêng. Đề tài chỉ dùng các Event ID sau (sau khi đã loại bớt một số loại
ít liên quan đến 8 kỹ thuật trong phạm vi, xem `src/ky_hieu.py`):

| Event ID | Tên sự kiện | Dùng để phát hiện |
|---|---|---|
| 1 | Tạo tiến trình (Process Create) | Dòng lệnh chạy chương trình, cờ tham số |
| 3 | Kết nối mạng (Network Connection) | Kết nối ra ngoài, ví dụ cổng RDP 3389 |
| 10 | Truy cập tiến trình (Process Access) | Mở bộ nhớ tiến trình khác (ví dụ lsass.exe) |
| 11 | Tạo file (File Create) | File mới tạo trong thư mục Startup, file .rdp |
| 12 | Tạo/xóa khóa registry (Registry Object Create/Delete) | Tạo hoặc xóa khóa registry |
| 13 | Ghi giá trị registry (Registry Value Set) | Ghi giá trị vào khóa tự khởi động (Run...) |
| 14 | Đổi tên khóa registry (Registry Object Rename) | Đổi tên khóa registry |

Ngoài Sysmon, đề tài còn dùng log PowerShell Script Block Logging, Event ID
4104, ghi lại nội dung đầy đủ của script/lệnh PowerShell đã chạy, kể cả khi
lệnh bị mã hóa base64 hoặc viết rút gọn — đây là nguồn quan trọng để phát
hiện T1059.001 vì dòng lệnh đầy đủ không phải lúc nào cũng có trong Event
ID 1 của Sysmon.

## 2.2. Khung MITRE ATT&CK

MITRE ATT&CK là khung tri thức công khai mô tả hành vi kẻ tấn công theo hai
cấp: chiến thuật (tactic — mục tiêu giai đoạn, ví dụ "duy trì quyền truy
cập") và kỹ thuật (technique — cách cụ thể để đạt mục tiêu đó, ví dụ "thêm
giá trị vào khóa Run của registry"), xây dựng từ các báo cáo tấn công thật
đã công bố (MITRE, truy cập 2026). Mỗi kỹ thuật có mã riêng (ví dụ
T1547.001), có thể có kỹ thuật con (sub-technique, phần sau dấu chấm) mô tả
cách thực hiện cụ thể hơn. Mục tiêu chính của khung này là tạo một ngôn ngữ
mô tả hành vi chung, để các đội phòng thủ trao đổi và so sánh khả năng phát
hiện với nhau, thay vì chỉ mô tả bằng tên nhóm tấn công hay tên mã độc
(Strom và cộng sự, 2018).

Đề tài dùng ATT&CK theo hai cách: (1) làm khung đặt tên và mô tả cho 8 kỹ
thuật trong phạm vi nghiên cứu (đã liệt kê ở Chương 1, mục 1.3.3); (2) làm
nội dung cho công cụ `tra_mitre(ma)` mà agent gọi ở bước điều tra (mục 2.5
dưới đây) — trả về tên, mô tả, dấu vết bắt buộc và hoạt động hợp lệ dễ
nhầm của kỹ thuật, giúp SLM có thêm ngữ cảnh khi suy luận.

## 2.3. Mô hình ngôn ngữ nhỏ (SLM), Ollama và agent gọi công cụ

Mô hình ngôn ngữ nhỏ (Small Language Model — SLM) là mô hình ngôn ngữ có số
tham số nhỏ hơn nhiều so với các mô hình lớn thường thấy (dưới khoảng chục
tỷ tham số so với hàng trăm tỷ), đánh đổi một phần khả năng suy luận để đạt
được tốc độ nhanh hơn và có thể chạy trên phần cứng hạn chế (CPU, không cần
GPU rời). Đề tài dùng SLM khoảng 3–4 tỷ tham số, chạy qua Ollama — công cụ
mã nguồn mở cho phép tải và chạy mô hình ngôn ngữ cục bộ trên máy, cung cấp
API cục bộ để gửi prompt và nhận kết quả mà không cần gửi dữ liệu ra ngoài
(Ollama, truy cập 2026).

**Agent gọi công cụ (tool calling):** thay vì chỉ trả lời bằng văn bản tự
do, mô hình được yêu cầu trả về kết quả theo một định dạng có cấu trúc (ở
đây là JSON) mô tả một hành động cần thực hiện trong số các hành động cho
phép; chương trình đọc hành động đó, chạy một hàm Python tương ứng (ví dụ
tra cứu log, kiểm tra dấu vết), rồi đưa kết quả trở lại cho mô hình ở lượt
tiếp theo. Lặp lại nhiều lượt như vậy tạo thành một vòng lặp điều tra. Cách
dùng mô hình ngôn ngữ làm "bộ não" chọn hành động trong một vòng lặp kết hợp
công cụ bên ngoài là một hướng đang được dùng phổ biến để mở rộng khả năng
của mô hình ngôn ngữ trong vận hành an ninh, dù phần lớn ví dụ hiện có dùng
mô hình lớn qua API thay vì mô hình nhỏ chạy cục bộ như đề tài (Habibzadeh
và cộng sự, 2025). Trong đề tài, nhóm không dùng framework dựng sẵn
(LangChain, LangGraph) mà tự viết vòng lặp này; chi tiết cách ép định dạng
JSON và danh sách công cụ cụ thể trình bày ở mục 2.5.3.

## 2.4. Kỹ thuật fine-tune LoRA và QLoRA

Fine-tune (tinh chỉnh) là huấn luyện thêm một mô hình đã có sẵn trên một
tập dữ liệu nhỏ, hẹp hơn, để mô hình làm tốt hơn một việc cụ thể, mà không
cần huấn luyện lại từ đầu. LoRA (Low-Rank Adaptation) là một kỹ thuật
fine-tune không cập nhật trực tiếp toàn bộ trọng số gốc của mô hình (vốn
rất lớn), mà giữ nguyên trọng số gốc và chỉ huấn luyện thêm một cặp ma trận
nhỏ hơn nhiều (hạng thấp — low-rank) được cộng vào một số lớp nhất định của
mô hình; nhờ vậy số tham số cần huấn luyện giảm đi rất nhiều so với
fine-tune toàn bộ mô hình, trong khi chất lượng gần tương đương (Hu và cộng
sự, 2021). QLoRA là một cải tiến của LoRA, trong đó mô hình gốc được lượng
tử hóa (quantize) xuống độ chính xác thấp hơn (ví dụ 4-bit) trước khi gắn
thêm các ma trận LoRA để huấn luyện, giúp giảm mạnh dung lượng bộ nhớ GPU
cần dùng mà kết quả vẫn giữ được gần như fine-tune ở độ chính xác đầy đủ
(Dettmers và cộng sự, 2023). Đây là lý do nhóm chọn QLoRA 4-bit: cho phép
fine-tune Phi-4-mini-instruct trên GPU Tesla T4 (15 GB VRAM) của Google
Colab bản miễn phí, vốn không đủ bộ nhớ nếu fine-tune toàn bộ mô hình hoặc
dùng LoRA không lượng tử hóa. Kết quả fine-tune cụ thể (cấu hình, số liệu
loss, VRAM) trình bày ở Chương 3.

## 2.5. Phương pháp của agent

### 2.5.1. Định nghĩa hành vi

Một dòng log Sysmon chỉ là một hành động đơn lẻ (ví dụ "cmd.exe chạy
rundll32.exe"). Nhóm định nghĩa **hành vi** là một chuỗi hành động có thứ
tự, cùng máy, cùng phiên đăng nhập (hoặc cùng cây tiến trình cha-con), và
các hành động liên tiếp cách nhau không quá 300 giây.

### 2.5.2. Quy trình 6 bước

Agent xử lý mỗi phiên hoạt động qua 6 bước:

| Bước | Nội dung | Ai thực hiện |
|---|---|---|
| 1. Gom phiên | Gom sự kiện Sysmon theo máy, phiên đăng nhập, cây tiến trình | Python |
| 2. So khớp chuỗi | Đổi sự kiện thành ký hiệu hành vi, so với mẫu chuỗi đã học, lấy tối đa 3 kỹ thuật ứng viên (ngưỡng điểm 0,5) | Python |
| 3. Dấu vết bắt buộc | Tra cứu trong DuckDB xem phiên có đủ dấu vết bắt buộc của từng ứng viên không | Python + DuckDB |
| 4. Vòng lặp điều tra | SLM chọn công cụ (tra Event ID, tra MITRE, lấy log quanh, kiểm dấu vết) để điều tra sâu hơn, tối đa 6 lượt | SLM chọn, Python chạy |
| 5. Kiểm chứng | Kết luận chỉ được chấp nhận khi: mã nằm trong ứng viên, phiên đủ dấu vết, và dòng bằng chứng SLM nêu ra có thật và đúng là dòng dấu vết | Python |
| 6. Cảnh báo | SLM viết giải thích và đề xuất ứng phó từ các dòng bằng chứng đã qua kiểm chứng (chỉ bật khi demo) | SLM |

Quan trọng: các kỹ thuật nghi ngờ (ứng viên) ở bước 2–3 do chương trình
Python tính toán, SLM không tự "đặt giả thuyết" — SLM chỉ tham gia từ bước
4 để điều tra sâu hơn các ứng viên đã có, và kết luận của SLM luôn phải qua
bước 5 kiểm chứng bằng bằng chứng log thật trước khi được chấp nhận, không
được tin trực tiếp.

### 2.5.3. Cách đo kết quả

Agent được đo theo đơn vị phiên, dùng các chỉ số quen thuộc trong bài toán
phân loại: TP (phiên tấn công được kết luận đúng mã), FN (phiên tấn công
còn lại), FP (phiên bình thường bị kết luận, cộng phiên tấn công bị kết
luận sai mã), từ đó tính Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1 là
trung bình điều hòa của hai chỉ số trên, và tỷ lệ báo nhầm = số phiên bình
thường bị kết luận / tổng số phiên bình thường. Ngoài ra còn đo thời gian
xử lý trung bình mỗi phiên và độ sớm (số sự kiện từ đầu phiên đến khi đủ
điều kiện kết luận đúng, chỉ đo ở chế độ không lặp lại theo từng sự kiện).

### 2.5.4. So sánh với công cụ dựa trên luật (Sigma/Hayabusa)

Để có đối chứng, nhóm chạy Hayabusa — công cụ áp luật Sigma trực tiếp lên
file log Windows — trên cùng dữ liệu đã dùng cho agent, rồi khớp cảnh báo
của Hayabusa với từng phiên của agent theo (tên file, Event ID, thời điểm
UtcTime gốc trong EventData), không dùng RecordID hay cột Timestamp mặc
định của Hayabusa vì hai trường này không tương thích giữa hai hệ thống.
Một phiên tính là phát hiện đúng khi Hayabusa có cảnh báo đúng mã kỹ thuật
(so khớp qua nhãn MitreTags của luật), không chỉ "có cảnh báo bất kỳ". Kết
quả so sánh cụ thể trình bày ở Chương 3.

## 2.6. Dữ liệu

### 2.6.1. Nguồn dữ liệu

Log tấn công có nhãn lấy từ hai nguồn công khai: attack_data của Splunk —
kho dữ liệu log mẫu từ các kỹ thuật tấn công đã mô phỏng, có gắn nhãn kỹ
thuật ATT&CK (Splunk, truy cập 2026), dùng để huấn luyện mẫu chuỗi ký
hiệu; và EVTX-ATTACK-SAMPLES — kho file .evtx mẫu từ nhiều kỹ thuật tấn
công khác nhau do cộng đồng đóng góp (Bousseaden, truy cập 2026), dùng làm
bộ thử cố định, giữ tách biệt hoàn toàn khỏi dữ liệu huấn luyện. Một phần
dữ liệu bổ sung được lấy thêm từ kho OTRF Security Datasets cho một số kỹ
thuật; nguồn này nhóm chưa kiểm chứng kỹ nên không đưa vào danh mục tham
khảo chính thức ở đây.

Log hoạt động bình thường thu từ máy của 3 thành viên nhóm (cài Sysmon và
bật PowerShell Script Block Logging theo cùng một cấu hình) trong nhiều
tuần liên tiếp, và từ một máy thứ hai ngoài nhóm (thu riêng một đợt, không
dùng để học hay chỉnh agent, chỉ dùng để đo tỷ lệ báo nhầm ở lần đo cuối).

### 2.6.2. Gán nhãn và sinh ký hiệu

Mỗi sự kiện Sysmon/PowerShell được đổi thành một ký hiệu ngắn mang tên
hành động và tên tiến trình/tài nguyên liên quan (ví dụ `TAO_TIEN_TRINH:
certutil.exe`). Nhãn kỹ thuật của một file log được gán theo cây tiến
trình: tiến trình gốc có sự kiện khớp dấu vết bắt buộc của một kỹ thuật,
thì toàn bộ chuỗi ký hiệu của cây tiến trình đó được gán nhãn kỹ thuật ấy.
Việc gán nhãn đọc trực tiếp lệnh và sự kiện thật trong từng file, không
lấy từ kết quả mà agent trả về.

### 2.6.3. Bộ huấn luyện, bộ thử, bộ phát triển

- **Bộ huấn luyện:** chuỗi ký hiệu học từ các file attack_data đã gán
  nhãn, dùng để tạo mẫu chuỗi so khớp ở bước 2.
- **Bộ thử cố định:** giữ tách biệt hoàn toàn khỏi huấn luyện trong suốt
  quá trình phát triển, chỉ đo một lần duy nhất sau khi chốt cấu hình, là
  số liệu chính thức báo cáo hiệu năng.
- **Bộ phát triển:** dữ liệu tấn công riêng, dựng thêm trên máy ảo trong
  lúc phát triển, dùng để thử các thay đổi mà không làm "lộ" bộ thử.

Số liệu cụ thể của từng bộ (số file, số phiên theo từng kỹ thuật) trình bày
cùng kết quả thực nghiệm ở Chương 3.

## Tài liệu tham khảo dùng trong chương này

Bousseaden, S. (truy cập 2026). EVTX-ATTACK-SAMPLES.
https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES

Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). QLoRA:
Efficient Finetuning of Quantized LLMs. arXiv preprint arXiv:2305.14314.
https://arxiv.org/abs/2305.14314

Habibzadeh, A., Feyzi, F., & Atani, R. E. (2025). Large Language Models for
Security Operations Centers: A Comprehensive Survey. arXiv preprint
arXiv:2509.10858. https://arxiv.org/abs/2509.10858

Hu, E. J., Shen, Y., Wallis, P., Allen-Zhu, Z., Li, Y., Wang, S., Wang, L.,
& Chen, W. (2021). LoRA: Low-Rank Adaptation of Large Language Models.
arXiv preprint arXiv:2106.09685. https://arxiv.org/abs/2106.09685

Microsoft (truy cập 2026). Understanding Sysmon events.
https://learn.microsoft.com/en-us/windows/security/operating-system-security/sysmon/sysmon-events

MITRE (truy cập 2026). MITRE ATT&CK. https://attack.mitre.org

Ollama (truy cập 2026). Ollama Documentation. https://docs.ollama.com

Splunk (truy cập 2026). attack_data — A Repository of Curated Datasets
from Various Attacks. https://github.com/splunk/attack_data

Strom, B. E., Applebaum, A., Miller, D. P., Nickels, K. C., Pennington,
A. G., & Thomas, C. B. (2018). MITRE ATT&CK: Design and Philosophy.
https://www.mitre.org/sites/default/files/publications/pr-18-0944-11-mitre-attack-design-and-philosophy.pdf