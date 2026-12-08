# Chương 2. Cơ sở lý thuyết

## 2.1. Sysmon và các sự kiện log sử dụng

Sysmon (System Monitor) là một dịch vụ hệ thống của Microsoft, ghi lại chi
tiết các hoạt động trên Windows (tạo tiến trình, kết nối mạng, thay đổi
registry, tạo file...) vào kênh log Microsoft-Windows-Sysmon/Operational,
chi tiết hơn nhiều so với Event Viewer mặc định (Microsoft, truy cập 2026).
Mỗi sự kiện Sysmon mang theo một số trường chung quan trọng cho việc dựng
lại hành vi: `ProcessGuid`/`ParentProcessGuid` (định danh duy nhất của tiến
trình và tiến trình cha, dùng để dựng cây tiến trình), `LogonId` (định danh
phiên đăng nhập, dùng để gom sự kiện theo phiên — mục 2.5.1), `Image` (đường
dẫn file thực thi), `CommandLine` (dòng lệnh đầy đủ), và với riêng Event ID
10, `GrantedAccess` (mã quyền truy cập được cấp khi một tiến trình mở tiến
trình khác, ví dụ `0x1010` ứng với quyền đọc bộ nhớ — dùng để phân biệt mở
tiến trình để đọc bộ nhớ với các mục đích khác ít nguy hiểm hơn).

Mỗi loại hoạt động ứng với một Event ID riêng. Đề tài dùng các Event ID sau
(sau khi đã loại bớt một số loại ít liên quan đến 8 kỹ thuật trong phạm vi,
xem `src/ky_hieu.py`):

| Event ID | Tên sự kiện | Dùng để phát hiện kỹ thuật nào |
|---|---|---|
| 1 | Tạo tiến trình (Process Create) | T1105, T1059.001, T1053.005, T1136.001, T1070.001 (qua dòng lệnh); T1021.001 (chạy `mstsc.exe`) |
| 3 | Kết nối mạng (Network Connection) | T1021.001 (kết nối cổng 3389) |
| 10 | Truy cập tiến trình (Process Access) | T1003.001 (mở bộ nhớ `lsass.exe`) |
| 11 | Tạo file (File Create) | T1547.001 (file trong thư mục Startup); T1021.001 (file `.rdp`, cache Terminal Server Client) |
| 12 | Tạo/xóa khóa registry (Registry Object Create/Delete) | T1021.001 (khóa Terminal Server) |
| 13 | Ghi giá trị registry (Registry Value Set) | T1547.001 (khóa Run/RunOnce/RunOnceEx/RunServices/RunServicesOnce); T1021.001 (khóa Terminal Server) |
| 14 | Đổi tên khóa registry (Registry Object Rename) | T1021.001 (khóa Terminal Server) |

Ngoài Sysmon, đề tài còn dùng log PowerShell Script Block Logging, Event ID
4104, ghi lại nội dung đầy đủ của script/lệnh PowerShell đã chạy, kể cả khi
lệnh bị mã hóa base64 hoặc viết rút gọn. Event ID 4104 **không** nằm trong
dấu vết bắt buộc của kỹ thuật nào — dấu vết của T1059.001 chỉ dựa vào dòng
lệnh trong Event ID 1 của Sysmon (xem đoạn dưới). Event ID 4104 chỉ được
agent lấy thêm làm ngữ cảnh khi điều tra (công cụ `lay_log_quanh`, mục 2.5.3
dưới đây), giúp SLM đọc được nội dung script đầy đủ quanh thời điểm nghi
vấn, không phải là một trong các điều kiện kết luận.

**Dấu vết bắt buộc của từng kỹ thuật** (chi tiết trong `src/dau_vet.py`):

- **T1105 (Ingress Tool Transfer):** Event 1 với dòng lệnh tải file từ xa —
  `certutil` kèm `urlcache`/`verifyctl`, `bitsadmin` kèm `/transfer`, `curl`,
  `wget`, `Invoke-WebRequest` (hoặc viết tắt `iwr`), `DownloadFile`,
  `Start-BitsTransfer`.
- **T1059.001 (PowerShell):** Event 1, tiến trình là `powershell.exe` hoặc
  `pwsh.exe`, dòng lệnh có tham số ẩn/mã hóa/bỏ qua chính sách hoặc tải và
  chạy mã: `-enc`/`-encodedcommand`, `-nop`, `-windowstyle hidden`,
  `bypass`, `Invoke-Expression` (`iex`), `DownloadString`,
  `FromBase64String`, `Net.WebClient`.
- **T1053.005 (Scheduled Task):** Event 1, dòng lệnh `schtasks` kèm
  `/create`, hoặc `Register-ScheduledTask`/`New-ScheduledTask`.
- **T1547.001 (Registry Run Keys):** Event 13 ghi giá trị vào đúng một
  trong các khóa `Run`, `RunOnce`, `RunOnceEx`, `RunServices`,
  `RunServicesOnce`, hoặc Event 11 tạo file mới trong thư mục Startup. Chỉ
  tính thao tác **ghi** giá trị — thao tác **xóa** giá trị (Event 12) không
  tính là dấu vết, vì có thể là gỡ phần mềm hợp lệ (sửa tuần 8, K5).
- **T1136.001 (Create Account):** Event 1, dòng lệnh `net user ... /add`
  hoặc `New-LocalUser`.
- **T1003.001 (LSASS Memory):** Event 10, đối tượng bị truy cập là
  `lsass.exe`, quyền truy cập được cấp bao gồm quyền đọc bộ nhớ, trừ khi
  tiến trình gọi là tiến trình hệ thống lúc khởi động (`wininit.exe`,
  `csrss.exe`) — hai tiến trình này mở `lsass.exe` lúc khởi động Windows
  như một phần hoạt động bình thường.
- **T1021.001 (Remote Desktop):** tổng hợp từ nhiều loại sự kiện — Event 3
  kết nối tới cổng 3389, hoặc Event 1 chạy `mstsc.exe`, hoặc Event 12/13/14
  thao tác khóa registry Terminal Server, hoặc Event 11 tạo file `.rdp`
  hoặc file trong cache Terminal Server Client.
- **T1070.001 (Clear Event Logs):** Event 1, dòng lệnh `wevtutil` kèm `cl`
  (hoặc `clear-log`), `Clear-EventLog`, `Remove-EventLog`.

Dấu vết bắt buộc là điều kiện CẦN, không phải điều kiện ĐỦ: ví dụ quản trị
viên tạo một tác vụ hẹn giờ hợp lệ vẫn sinh ra đủ dấu vết của T1053.005.
Việc phân biệt hành vi tấn công với hoạt động quản trị hợp lệ là việc của
bước so khớp chuỗi (mục 2.5.2, bước 2) và bước kiểm chứng (bước 5), không
phải của bảng dấu vết này.

## 2.2. Khung MITRE ATT&CK

MITRE ATT&CK là khung tri thức công khai mô tả hành vi kẻ tấn công theo hai
cấp: chiến thuật (tactic — mục tiêu giai đoạn, ví dụ "duy trì quyền truy
cập") và kỹ thuật (technique — cách cụ thể để đạt mục tiêu đó, ví dụ "thêm
giá trị vào khóa Run của registry"), xây dựng từ các báo cáo tấn công thật
đã công bố (MITRE, truy cập 2026). Mỗi kỹ thuật có mã riêng (ví dụ
T1547.001), có thể có kỹ thuật con (sub-technique, phần sau dấu chấm) mô tả
cách thực hiện cụ thể hơn trong cùng một kỹ thuật cha — ví dụ T1021 (Remote
Services) có T1021.001 (Remote Desktop Protocol) là một trong các cách cụ
thể để "di chuyển ngang" giữa các máy. Mục tiêu chính của khung này là tạo
một ngôn ngữ mô tả hành vi chung, để các đội phòng thủ trao đổi và so sánh
khả năng phát hiện với nhau, thay vì chỉ mô tả bằng tên nhóm tấn công hay
tên mã độc (Strom và cộng sự, 2018).

Đề tài dùng ATT&CK theo hai cách: (1) làm khung đặt tên và mô tả cho 8 kỹ
thuật trong phạm vi nghiên cứu (đã liệt kê ở Chương 1, mục 1.3.3; dấu vết
cụ thể của từng kỹ thuật ở mục 2.1 trên); (2) làm nội dung cho công cụ
`tra_mitre(ma)` mà agent gọi ở bước điều tra (mục 2.5.2 dưới đây) — trả về
tên, mô tả, dấu vết bắt buộc và hoạt động hợp lệ dễ nhầm của kỹ thuật, giúp
SLM có thêm ngữ cảnh khi suy luận mà không cần nhớ sẵn toàn bộ khung ATT&CK.

## 2.3. Mô hình ngôn ngữ nhỏ (SLM), Ollama và agent gọi công cụ

Mô hình ngôn ngữ nhỏ (Small Language Model — SLM) là mô hình ngôn ngữ có số
tham số ít hơn đáng kể so với các mô hình ngôn ngữ lớn phổ biến hiện nay,
đánh đổi một phần khả năng suy luận để đạt tốc độ nhanh hơn và có thể chạy
trên phần cứng hạn chế (CPU, không cần GPU rời). Đề tài dùng SLM khoảng 3–4
tỷ tham số, chạy qua Ollama — công cụ mã nguồn mở cho phép tải và chạy mô
hình ngôn ngữ cục bộ trên máy, cung cấp API cục bộ để gửi prompt và nhận
kết quả mà không cần gửi dữ liệu ra ngoài (Ollama, truy cập 2026).

**Ép định dạng JSON:** để SLM trả về đúng một hành động có thể đọc được
bằng chương trình (thay vì văn bản tự do), nhóm dùng tham số `format` của
API Ollama, cho phép ép đầu ra của mô hình phải khớp một khuôn (schema)
JSON định trước — ví dụ bắt buộc có trường "hanh_dong" nhận một trong các
giá trị cho phép, và các trường tham số tương ứng (Ollama, truy cập 2026).
Cách này không cần mô hình đã được huấn luyện riêng cho gọi hàm (function
calling) kiểu một số mô hình thương mại, chỉ cần mô hình đủ khả năng làm
theo khuôn được ép ở tầng suy luận.

**Agent gọi công cụ (tool calling) và mẫu ReAct:** thay vì chỉ trả lời bằng
văn bản tự do, mô hình được yêu cầu trả về kết quả theo khuôn JSON ở trên,
mô tả một hành động cần thực hiện trong số các hành động cho phép; chương
trình đọc hành động đó, chạy một hàm Python tương ứng (ví dụ tra cứu log,
kiểm tra dấu vết), rồi đưa kết quả trở lại cho mô hình ở lượt tiếp theo.
Lặp lại nhiều lượt như vậy tạo thành một vòng lặp điều tra. Cách xen kẽ
giữa bước mô hình "suy nghĩ" (chọn hành động tiếp theo dựa trên thông tin
đã có) và bước "hành động" (gọi công cụ lấy thêm thông tin thật từ bên
ngoài) gần với mẫu ReAct, trong đó mô hình xen kẽ một vệt suy luận bằng
ngôn ngữ tự nhiên với các hành động truy vấn nguồn bên ngoài; theo nhóm đề
xuất mẫu này, cách làm này giúp mô hình bớt "ảo giác" hơn so với chỉ suy
luận không có thông tin ngoài (chuỗi suy nghĩ thuần túy), đồng thời vẫn giữ
được một vệt suy luận tường minh, dễ theo dõi hơn so với agent chỉ hành
động mà không giải thích (Yao và cộng sự, 2022). Khác với ReAct bản gốc
(sinh câu suy luận bằng văn bản tự do xen giữa các hành động), vòng lặp của
nhóm ép mỗi lượt chỉ trả về đúng một hành động dạng JSON, không có câu suy
luận tự do kèm theo — đơn giản hơn để kiểm soát và kiểm chứng ở bước 5
(mục 2.5.2), nhưng cũng kém tường minh hơn về lý do mô hình chọn hành động
đó.

Cách dùng mô hình ngôn ngữ làm "bộ não" chọn hành động trong một vòng lặp
kết hợp công cụ bên ngoài là một hướng đang được dùng phổ biến để mở rộng
khả năng của mô hình ngôn ngữ trong vận hành an ninh, dù các ví dụ hiện có
thường dùng mô hình lớn qua API thay vì mô hình nhỏ chạy cục bộ như đề tài
(Habibzadeh và cộng sự, 2025). Trong đề tài, nhóm không dùng framework dựng
sẵn (LangChain, LangGraph) mà tự viết vòng lặp này; danh sách công cụ cụ
thể trình bày ở mục 2.5.2.

## 2.4. Lượng tử hóa mô hình và kỹ thuật fine-tune LoRA, QLoRA

**Lượng tử hóa (quantization):** là kỹ thuật giảm độ chính xác số dùng để
lưu trọng số mô hình (ví dụ từ số thực 16-bit xuống số nguyên 4-bit), đánh
đổi một phần độ chính xác để giảm mạnh dung lượng lưu trữ và bộ nhớ cần
dùng khi chạy mô hình. GGUF là một định dạng file nhị phân do dự án
llama.cpp giới thiệu, lưu cả trọng số đã lượng tử hóa lẫn thông tin đi kèm
(tokenizer, metadata) trong một file duy nhất, hiện là định dạng phổ biến
để phân phối mô hình ngôn ngữ đã lượng tử hóa cho việc chạy cục bộ, được
nhiều công cụ hỗ trợ trong đó có Ollama (ggml-org, truy cập 2026). Đề tài
dùng mô hình đã lượng tử hóa dạng GGUF (ví dụ Q4_K_M — lượng tử hóa 4-bit)
để chạy qua Ollama trên CPU.

**Fine-tune (tinh chỉnh)** là huấn luyện thêm một mô hình đã có sẵn trên
một tập dữ liệu nhỏ, hẹp hơn, để mô hình làm tốt hơn một việc cụ thể, mà
không cần huấn luyện lại từ đầu. LoRA (Low-Rank Adaptation) là một kỹ thuật
fine-tune không cập nhật trực tiếp toàn bộ trọng số gốc của mô hình (vốn
rất lớn), mà giữ nguyên trọng số gốc và chỉ huấn luyện thêm một cặp ma trận
nhỏ hơn nhiều (hạng thấp — low-rank) được cộng vào một số lớp nhất định của
mô hình; nhờ vậy số tham số cần huấn luyện giảm đi rất nhiều so với
fine-tune toàn bộ mô hình, trong khi chất lượng gần tương đương (Hu và cộng
sự, 2021). QLoRA là một cải tiến của LoRA, trong đó mô hình gốc được lượng
tử hóa xuống độ chính xác thấp hơn (ví dụ 4-bit) trước khi gắn thêm các ma
trận LoRA để huấn luyện, giúp giảm mạnh dung lượng bộ nhớ GPU cần dùng mà
kết quả vẫn giữ được gần như fine-tune ở độ chính xác đầy đủ (Dettmers và
cộng sự, 2023). Nhóm chọn QLoRA 4-bit để fine-tune Phi-4-mini-instruct trên
GPU Tesla T4 (15 GB VRAM) của Google Colab bản miễn phí; nhóm chưa thử
fine-tune bằng LoRA không lượng tử hóa trên cùng phần cứng nên không so
sánh được mức tiết kiệm bộ nhớ cụ thể giữa hai cách. Kết quả fine-tune cụ
thể (cấu hình, số liệu loss, VRAM) trình bày ở Chương 3.

## 2.5. Phương pháp của agent

*(Mục này là bản tóm tắt để đánh dấu — Khôi sẽ viết đầy đủ từ
`docs/bao-cao/phuong-phap.md`.)*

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
| 4. Vòng lặp điều tra | SLM chọn công cụ (tra Event ID, tra MITRE, lấy log quanh, kiểm dấu vết, **kết luận**) để điều tra sâu hơn, tối đa 6 lượt | SLM chọn, Python chạy |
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
xử lý trung bình mỗi phiên, và độ sớm (số sự kiện từ đầu phiên đến khi đủ
điều kiện kết luận đúng) — độ sớm không đo ở chế độ vòng lặp điều tra vì
chạy lại cả vòng lặp sau mỗi sự kiện mới quá chậm trên CPU khi đo số lượng
lớn.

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

*(Mục này là bản tóm tắt để đánh dấu — Khôi sẽ viết đầy đủ từ
`docs/bao-cao/du-lieu.md`.)*

### 2.6.1. Nguồn dữ liệu

Log tấn công có nhãn lấy từ hai nguồn công khai: attack_data của Splunk —
kho dữ liệu log mẫu từ các kỹ thuật tấn công đã mô phỏng, có gắn nhãn kỹ
thuật ATT&CK (Splunk, truy cập 2026), dùng để huấn luyện mẫu chuỗi ký
hiệu; và EVTX-ATTACK-SAMPLES — kho file .evtx mẫu từ nhiều kỹ thuật tấn
công khác nhau do cộng đồng đóng góp (Bousseaden, truy cập 2026), dùng làm
bộ thử cố định, giữ tách biệt hoàn toàn khỏi dữ liệu huấn luyện.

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
  quá trình phát triển. Đã đo vài lần ở tuần 5–6 với các cấu hình khi đó;
  chỉ riêng lần đo với cấu hình đã khóa ở tuần 8 là đo một lần duy nhất và
  là số liệu chính thức báo cáo hiệu năng. Phần dữ liệu thật sự chưa ai
  xem trước khi đo là log của máy lạ thứ hai (thu riêng cho lần đo cuối).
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

ggml-org (truy cập 2026). GGUF — GGML Universal File Format Specification.
https://github.com/ggml-org/ggml/blob/master/docs/gguf.md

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

Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y.
(2022). ReAct: Synergizing Reasoning and Acting in Language Models. arXiv
preprint arXiv:2210.03629. https://arxiv.org/abs/2210.03629