# Chương 2. Cơ sở lý thuyết

## 2.1. Sysmon và các sự kiện log sử dụng

### 2.1.1. Các trường dữ liệu chung và Event ID sử dụng

Sysmon (System Monitor) là một dịch vụ hệ thống của Microsoft, ghi lại chi
tiết các hoạt động trên Windows (tạo tiến trình, kết nối mạng, thay đổi
registry, tạo file...) vào kênh log Microsoft-Windows-Sysmon/Operational,
chi tiết hơn nhiều so với Event Viewer mặc định [7].
Mỗi sự kiện Sysmon mang theo một số trường chung quan trọng cho việc dựng
lại hành vi: `ProcessGuid`/`ParentProcessGuid` (định danh duy nhất của tiến
trình và tiến trình cha, dùng để dựng cây tiến trình), `LogonId` (định danh
phiên đăng nhập, dùng để gom sự kiện theo phiên — mục 2.5.1), `Image` (đường
dẫn file thực thi), `CommandLine` (dòng lệnh đầy đủ), và với riêng Event ID
10, `GrantedAccess` (mã quyền truy cập được cấp khi một tiến trình mở tiến
trình khác, ví dụ `0x1010` ứng với quyền đọc bộ nhớ — dùng để phân biệt mở
tiến trình để đọc bộ nhớ với các mục đích khác ít nguy hiểm hơn).

Sysmon có thể ghi hơn 20 loại sự kiện khác nhau (ví dụ Event ID 7 — nạp
thư viện DLL, Event ID 22 — truy vấn DNS), nhưng đề tài chỉ dùng 7 loại
liệt kê ở Bảng 2.1 vì đây là các loại đủ để nhận diện dấu vết của 8 kỹ
thuật trong phạm vi (Chương 1, mục 1.3.3); các loại sự kiện khác có thể
hữu ích nếu đề tài mở rộng thêm kỹ thuật ở hướng phát triển (Chương 4, mục
4.4). Mỗi loại hoạt động ứng với một Event ID riêng (sau khi đã loại bớt
một số loại ít liên quan đến 8 kỹ thuật, xem `src/ky_hieu.py`):

*Bảng 2.1. Các Event ID dùng trong đề tài và kỹ thuật liên quan*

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
lệnh trong Event ID 1 của Sysmon (xem mục 2.1.2). Event ID 4104 chỉ được
agent lấy thêm làm ngữ cảnh khi điều tra (công cụ `lay_log_quanh`, mục 2.5.2
dưới đây), giúp SLM đọc được nội dung script đầy đủ quanh thời điểm nghi
vấn, không phải là một trong các điều kiện kết luận.

### 2.1.2. Dấu vết bắt buộc của từng kỹ thuật

Dấu vết bắt buộc của từng kỹ thuật (chi tiết trong `src/dau_vet.py`):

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
Tương tự, một phần mềm diệt virus hợp lệ tự thêm chương trình vào khóa Run
khi cài đặt cũng sinh ra dấu vết giống hệt T1547.001; đây là lý do bước so
khớp chuỗi (mục 2.5.2) cần một lớp "bình thường" học từ log thật, không chỉ
dựa vào bảng dấu vết này. Việc phân biệt hành vi tấn công với hoạt động
quản trị hợp lệ là việc của bước so khớp chuỗi (mục 2.5.2, bước 2, nhờ lớp
"bình thường" trong mẫu chuỗi) và của SLM ở bước 4 (có thể kết luận
BINH_THUONG), không phải của bảng dấu vết này. Bước 5 kiểm chứng chỉ bảo
đảm một kết luận có đủ dấu vết và có dòng bằng chứng thật; nó không phân
biệt được tấn công với quản trị hợp lệ khi cả hai để lại cùng một dấu vết.

### 2.1.3. Ví dụ một sự kiện Sysmon thực tế

Để minh họa bảng Event ID và dấu vết ở trên, dưới đây là một sự kiện Event ID
1 thật trong log chuỗi tấn công T1 mà nhóm tạo trên máy ảo DACN-LAB (bước tải
công cụ, kỹ thuật T1105); các trường ít liên quan đã được lược bớt:

```
Event ID: 1 (Process Create)
UtcTime: 2026-11-24 17:08:56.336
Computer: DACN-LAB
User: DACN-LAB\lab
Image: C:\Windows\System32\certutil.exe
CommandLine: "C:\WINDOWS\system32\certutil.exe" -urlcache -split -f http://192.168.159.1:8000/a.txt a.txt
ParentImage: C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe
LogonId: 0x91427
```

Theo bảng dấu vết T1105 ở mục 2.1.2, sự kiện này đủ điều kiện làm dấu vết vì
là Event ID 1 có `CommandLine` chứa `certutil` kèm `-urlcache`, đúng mẫu mà
`src/dau_vet.py` tìm kiếm. Trường `LogonId` (`0x91427`) được agent dùng ở bước
1 để gom sự kiện này vào cùng phiên với các sự kiện khác của lần đăng nhập đó
(mục 2.5.1), còn `ParentImage` cho biết `certutil.exe` được gọi từ
`powershell.exe`: lệnh tải về là một bước trong chuỗi lệnh PowerShell chứ
không phải một sự kiện đứng riêng.

## 2.2. Khung MITRE ATT&CK

### 2.2.1. Khái niệm chiến thuật và kỹ thuật

MITRE ATT&CK là khung tri thức công khai mô tả hành vi kẻ tấn công theo hai
cấp: chiến thuật (tactic — mục tiêu giai đoạn, ví dụ "duy trì quyền truy
cập") và kỹ thuật (technique — cách cụ thể để đạt mục tiêu đó, ví dụ "thêm
giá trị vào khóa Run của registry"), xây dựng từ các báo cáo tấn công thật
đã công bố [8]. Mỗi kỹ thuật có mã riêng (ví dụ
T1547.001), có thể có kỹ thuật con (sub-technique, phần sau dấu chấm) mô tả
cách thực hiện cụ thể hơn trong cùng một kỹ thuật cha — ví dụ T1021 (Remote
Services) có T1021.001 (Remote Desktop Protocol) là một trong các cách cụ
thể để "di chuyển ngang" giữa các máy. Mục tiêu chính của khung này là tạo
một ngôn ngữ mô tả hành vi chung, để các đội phòng thủ trao đổi và so sánh
khả năng phát hiện với nhau, thay vì chỉ mô tả bằng tên nhóm tấn công hay
tên mã độc [14].

Ví dụ, kỹ thuật cha T1547 (Boot or Logon Autostart Execution) có nhiều kỹ
thuật con khác nhau theo cách cụ thể để tự khởi động chương trình; đề tài
chỉ dùng T1547.001 (Registry Run Keys / Startup Folder), tức việc thêm giá
trị vào khóa Run của registry hoặc đặt file vào thư mục Startup — hai cách
cụ thể trong số nhiều cách mà kỹ thuật cha T1547 bao quát. Cách đặt tên có
cấu trúc "mã cha.số con" này giúp công cụ `tra_mitre(ma)` của agent (mục
2.5.2) trả về đúng một mô tả hẹp, thay vì một mô tả chung chung ở mức kỹ
thuật cha.

### 2.2.2. Cách đề tài dùng ATT&CK

Đề tài dùng ATT&CK theo hai cách: (1) làm khung đặt tên và mô tả cho 8 kỹ
thuật trong phạm vi nghiên cứu (đã liệt kê ở Chương 1, mục 1.3.3; dấu vết
cụ thể của từng kỹ thuật ở mục 2.1.2 trên); (2) làm nội dung cho công cụ
`tra_mitre(ma)` mà agent gọi ở bước điều tra (mục 2.5.2 dưới đây) — trả về
tên, mô tả, dấu vết bắt buộc và hoạt động hợp lệ dễ nhầm của kỹ thuật, giúp
SLM có thêm ngữ cảnh khi suy luận mà không cần nhớ sẵn toàn bộ khung ATT&CK.

## 2.3. Mô hình ngôn ngữ nhỏ (SLM), Ollama và agent gọi công cụ

### 2.3.1. SLM, Ollama và ép định dạng JSON

Mô hình ngôn ngữ nhỏ (Small Language Model — SLM) là mô hình ngôn ngữ có số
tham số ít hơn đáng kể so với các mô hình ngôn ngữ lớn phổ biến hiện nay,
đánh đổi một phần khả năng suy luận để đạt tốc độ nhanh hơn và có thể chạy
trên phần cứng hạn chế (CPU, không cần GPU rời). Đề tài dùng SLM khoảng 3–4
tỷ tham số, chạy qua Ollama — công cụ mã nguồn mở cho phép tải và chạy mô
hình ngôn ngữ cục bộ trên máy, cung cấp API cục bộ để gửi prompt và nhận
kết quả mà không cần gửi dữ liệu ra ngoài [9].

**Ép định dạng JSON:** để SLM trả về đúng một hành động có thể đọc được
bằng chương trình (thay vì văn bản tự do), nhóm dùng tham số `format` của
API Ollama, cho phép ép đầu ra của mô hình phải khớp một khuôn (schema)
JSON định trước — ví dụ bắt buộc có trường "hanh_dong" nhận một trong các
giá trị cho phép, và các trường tham số tương ứng [9].
Cách này không cần mô hình đã được huấn luyện riêng cho gọi hàm (function
calling) kiểu một số mô hình thương mại, chỉ cần mô hình đủ khả năng làm
theo khuôn được ép ở tầng suy luận.

Khuôn JSON dùng cho mỗi lượt của vòng lặp điều tra (rút gọn từ hàm
`khuon_json` trong `src/dieu_tra.py`):

```json
{
  "type": "object",
  "properties": {
    "giai_thich": {"type": "string", "maxLength": 300},
    "hanh_dong": {"type": "string",
                  "enum": ["tra_event_id", "tra_mitre", "lay_log_quanh", "kiem_dau_vet", "ket_luan"]},
    "id": {"type": "integer"},
    "ma": {"type": "string"},
    "thoi_diem": {"type": "string"},
    "phut": {"type": "number"},
    "bang_chung": {"type": "array", "items": {"type": "integer", "minimum": 1}, "maxItems": 3}
  },
  "required": ["giai_thich", "hanh_dong"]
}
```

Các tham số nằm cùng cấp với `hanh_dong`: `id` dùng cho `tra_event_id` (chỉ
nhận các Event ID đề tài dùng), `ma` dùng cho `tra_mitre`, `kiem_dau_vet` và
`ket_luan` (chỉ nhận mã của 8 kỹ thuật hoặc BINH_THUONG), `thoi_diem` và
`phut` dùng cho `lay_log_quanh`, còn `bang_chung` là số thứ tự các dòng log
được dẫn làm bằng chứng (tối đa 3 dòng). Khuôn được tạo lại ở mỗi lượt: hành
động vừa bị khóa vì gọi lặp được bỏ khỏi `enum`; ở hai lượt cuối `enum` chỉ
còn `ket_luan`, `ma` chỉ còn các ứng viên của phiên cộng BINH_THUONG, và `ma`,
`bang_chung` trở thành trường bắt buộc.

Khi gọi API `chat` của Ollama, khuôn này được truyền vào tham số `format`;
Ollama bảo đảm JSON trả về khớp đúng cấu trúc (đủ trường, đúng kiểu,
`hanh_dong` chỉ nhận một trong các giá trị liệt kê), nên chương trình không
cần tự viết thêm bộ phân tích cú pháp để dò lỗi định dạng.

### 2.3.2. Agent gọi công cụ và mẫu ReAct

Thay vì chỉ trả lời bằng văn bản tự do, mô hình được yêu cầu trả về kết quả
theo khuôn JSON ở trên, mô tả một hành động cần thực hiện trong số các hành
động cho phép; chương trình đọc hành động đó, chạy một hàm Python tương ứng
(ví dụ tra cứu log, kiểm tra dấu vết), rồi đưa kết quả trở lại cho mô hình
ở lượt tiếp theo. Lặp lại nhiều lượt như vậy tạo thành một vòng lặp điều
tra. Ví dụ một lượt trong vòng lặp điều tra: SLM nhận thông tin ứng viên
T1003.001 đã đủ dấu vết, trả về `giai_thich`: "Cần xem thêm log quanh thời
điểm mở lsass.exe để biết tiến trình gọi có hợp lệ không", `hanh_dong`: `lay_log_quanh`, kèm `thoi_diem` (một dòng log như "L5" hoặc mốc giờ) và `phut` (bán kính cửa sổ, mặc định 2, tối đa 30 phút); Python lấy các sự kiện cùng máy, cùng LogonId trong cửa sổ đó và trả về tối đa 20 dòng mới chưa có trong log đã đưa cho SLM, rồi SLM dùng thông tin đó cho lượt tiếp theo.
Toàn bộ quá trình này được ghi lại trong file log của agent, giúp người đọc
xem lại được từng bước suy luận chứ không chỉ kết luận cuối cùng.

Cách xen kẽ giữa bước mô hình "suy nghĩ" (chọn hành động tiếp theo dựa trên
thông tin đã có) và bước "hành động" (gọi công cụ lấy thêm thông tin thật
từ bên ngoài) gần với mẫu ReAct, trong đó mô hình xen kẽ một vệt suy luận
bằng ngôn ngữ tự nhiên với các hành động truy vấn nguồn bên ngoài; theo
nhóm đề xuất mẫu này, cách làm này giúp mô hình bớt "ảo giác" hơn so với
chỉ suy luận không có thông tin ngoài (chuỗi suy nghĩ thuần túy), đồng thời
vẫn giữ được một vệt suy luận tường minh, dễ theo dõi hơn so với agent chỉ
hành động mà không giải thích [16]. Vòng lặp của nhóm giữ
đúng cặp "suy nghĩ – hành động" của ReAct: mỗi lượt, khuôn JSON bắt buộc có
trường `giai_thich` (tối đa 300 ký tự) ghi lý do, đi kèm một hành động và
tham số. Khác ReAct bản gốc ở ba điểm: hành động chỉ được chọn trong danh
sách cho phép và bị ép ở tầng sinh bằng khuôn JSON; hành động gọi lặp bị
khóa, hai lượt cuối chỉ còn được kết luận; và kết luận phải qua bước kiểm
chứng độc lập (bước 5, mục 2.5.2) mới được chấp nhận. Nhờ vậy vòng lặp dễ
kiểm soát hơn, nhưng lời giải thích của mô hình bị giới hạn độ dài.

Cách dùng mô hình ngôn ngữ làm "bộ não" chọn hành động trong một vòng lặp
kết hợp công cụ bên ngoài là một hướng đang được dùng phổ biến để mở rộng
khả năng của mô hình ngôn ngữ trong vận hành an ninh, dù các ví dụ hiện có
thường dùng mô hình lớn qua API thay vì mô hình nhỏ chạy cục bộ như đề tài [4]. Trong đề tài, nhóm không dùng framework dựng
sẵn (LangChain, LangGraph) mà tự viết vòng lặp này; danh sách công cụ cụ
thể trình bày ở mục 2.5.2.

## 2.4. Lượng tử hóa mô hình và kỹ thuật fine-tune LoRA, QLoRA

### 2.4.1. Lượng tử hóa và định dạng GGUF

**Lượng tử hóa (quantization):** là kỹ thuật giảm độ chính xác số dùng để
lưu trọng số mô hình (ví dụ từ số thực 16-bit xuống số nguyên 4-bit), đánh
đổi một phần độ chính xác để giảm mạnh dung lượng lưu trữ và bộ nhớ cần
dùng khi chạy mô hình. GGUF là một định dạng file nhị phân do dự án
llama.cpp giới thiệu, lưu cả trọng số đã lượng tử hóa lẫn thông tin đi kèm
(tokenizer, metadata) trong một file duy nhất, hiện là định dạng phổ biến
để phân phối mô hình ngôn ngữ đã lượng tử hóa cho việc chạy cục bộ, được
nhiều công cụ hỗ trợ trong đó có Ollama [3]. Đề tài
dùng mô hình đã lượng tử hóa dạng GGUF (ví dụ Q4_K_M — lượng tử hóa 4-bit)
để chạy qua Ollama trên CPU.

Trong các mức lượng tử hóa GGUF phổ biến, nhóm chọn Q4_K_M (4-bit, biến
thể "K-quant" cỡ trung) thay vì mức thấp hơn (ví dụ Q2_K) hoặc cao hơn
(Q8_0): mức 4-bit đã được nhiều mô hình phát hành sẵn trên Ollama (bao gồm
phi4-mini dùng trong đề tài) kèm theo, giảm đáng kể dung lượng so với trọng
số gốc 16-bit mà không cần nhóm tự lượng tử hóa lại, phù hợp với việc chạy
trên CPU không có GPU rời.

### 2.4.2. Fine-tune: LoRA và QLoRA

**Fine-tune (tinh chỉnh)** là huấn luyện thêm một mô hình đã có sẵn trên
một tập dữ liệu nhỏ, hẹp hơn, để mô hình làm tốt hơn một việc cụ thể, mà
không cần huấn luyện lại từ đầu. LoRA (Low-Rank Adaptation) là một kỹ thuật
fine-tune không cập nhật trực tiếp toàn bộ trọng số gốc của mô hình (vốn
rất lớn), mà giữ nguyên trọng số gốc và chỉ huấn luyện thêm một cặp ma trận
nhỏ hơn nhiều (hạng thấp — low-rank) được cộng vào một số lớp nhất định của
mô hình; nhờ vậy số tham số cần huấn luyện giảm đi rất nhiều so với
fine-tune toàn bộ mô hình, trong khi chất lượng gần tương đương [5]. Ví dụ, với một lớp tuyến tính có ma trận trọng số kích thước
d×d, fine-tune toàn bộ cần huấn luyện d² tham số; LoRA hạng r chỉ cần huấn
luyện thêm 2·d·r tham số cho cặp ma trận hạng thấp, nhỏ hơn rất nhiều khi
r ≪ d (ví dụ r = 16, trong khi d ở một mô hình ngôn ngữ cỡ vài tỷ tham số
có thể lên tới hàng nghìn). QLoRA là một cải tiến của LoRA, trong đó mô
hình gốc được lượng tử hóa xuống độ chính xác thấp hơn (ví dụ 4-bit) trước
khi gắn thêm các ma trận LoRA để huấn luyện, giúp giảm mạnh dung lượng bộ
nhớ GPU cần dùng mà kết quả vẫn giữ được gần như fine-tune ở độ chính xác
đầy đủ [2]. Nhóm chọn QLoRA 4-bit để fine-tune
Phi-4-mini-instruct trên GPU Tesla T4 (15 GB VRAM) của Google Colab bản
miễn phí; nhóm chưa thử fine-tune bằng LoRA không lượng tử hóa trên cùng
phần cứng nên không so sánh được mức tiết kiệm bộ nhớ cụ thể giữa hai
cách. Kết quả fine-tune cụ thể (cấu hình, số liệu loss, VRAM) trình bày ở
Chương 3.

## 2.5. Phương pháp của agent

### 2.5.1. Định nghĩa hành vi

Một dòng log Sysmon chỉ ghi lại một hành động đơn lẻ, ví dụ "cmd.exe chạy rundll32.exe". Theo góp ý của giảng viên
hướng dẫn ở tuần 1, đề tài coi **hành vi** là một chuỗi hành động có thứ tự. Các hành động trong cùng một hành vi phải
thỏa đồng thời các điều kiện ở Bảng 2.2.

*Bảng 2.2. Điều kiện để các sự kiện thuộc cùng một hành vi*

| Điều kiện | Cách xác định trong log |
|---|---|
| Cùng máy | Trường `Computer` |
| Cùng phiên đăng nhập | Trường `LogonId`, lấy từ Event 1 của tiến trình; sự kiện khác nhận `LogonId` theo cây tiến trình |
| Hoặc cùng cây tiến trình | `ProcessGuid` và `ParentProcessGuid` |
| Liền nhau về thời gian | Hai sự kiện liên tiếp cách nhau không quá 300 giây |

Nhóm dùng thêm `LogonId` chứ không chỉ dựa vào cây tiến trình, vì kẻ tấn công có thể nhờ một dịch vụ khác chạy lệnh
hộ, làm đứt quan hệ cha – con giữa các tiến trình. Ngưỡng 300 giây được chọn từ tuần 2 và chưa được thử nghiệm có hệ
thống với các giá trị khác.

### 2.5.2. Quy trình 6 bước

Trước khi xét, log được đọc và chuẩn hóa về một bảng chung `su_kien` trong DuckDB gồm 14 cột (`src/doc_log.py`), trong
đó có thời gian, Event ID, máy, tiến trình thực hiện, tiến trình cha, dòng lệnh, người dùng, `LogonId`, đối tượng bị
tác động và quyền truy cập. Nguồn log là file `.evtx` đã xuất, hoặc sự kiện mới đọc thẳng từ kênh nhật ký khi theo dõi
trực tiếp. Sau đó mỗi phiên đi qua 6 bước:

*Bảng 2.3. Quy trình 6 bước của agent*

| Bước | Nội dung | Ai thực hiện |
|---|---|---|
| 1. Gom phiên | Gom sự kiện theo máy, phiên đăng nhập, cây tiến trình | Python |
| 2. So khớp chuỗi | Đổi sự kiện thành ký hiệu hành vi, chấm điểm với mẫu chuỗi đã học, lấy tối đa 3 kỹ thuật ứng viên (ngưỡng 0,5) | Python |
| 3. Dấu vết bắt buộc | Truy vấn DuckDB xem phiên có đủ dấu vết bắt buộc của từng ứng viên không | Python + DuckDB |
| 4. Vòng lặp điều tra | SLM chọn công cụ (tra Event ID, tra MITRE, lấy log quanh, kiểm dấu vết, kết luận), tối đa 6 lượt | SLM chọn, Python chạy |
| 5. Kiểm chứng | Kết luận chỉ được nhận khi mã nằm trong ứng viên, phiên đủ dấu vết, và dòng bằng chứng có thật và đúng là dòng dấu vết | Python |
| 6. Cảnh báo | SLM viết giải thích và đề xuất ứng phó từ các dòng bằng chứng đã qua kiểm chứng (chỉ bật khi demo) | SLM |

Các kỹ thuật nghi ngờ (ứng viên) ở bước 2–3 do Python tính ra; SLM không tự đặt giả thuyết. SLM chỉ tham gia từ bước 4
để điều tra sâu hơn các ứng viên đã có, và mọi kết luận của SLM đều phải qua bước 5. Hình 3.2 và Hình 3.3 ở Chương 3 vẽ
lại quy trình này dưới dạng sơ đồ hoạt động và sơ đồ tuần tự.

**Bước 1 – Gom phiên.** Agent dựng cây tiến trình cha – con từ Event 1, gắn `LogonId` cho mọi sự kiện, gom theo cặp
(máy, `LogonId`), và tách phiên khi hai sự kiện liên tiếp cách nhau quá 300 giây (`src/gom_phien.py`).

**Bước 2 – Đổi sang ký hiệu và so khớp chuỗi.** Mỗi sự kiện được đổi thành một ký hiệu hành vi gồm loại hành động và
đối tượng (`src/ky_hieu.py`). Ký hiệu bỏ đi những chi tiết thay đổi giữa các lần chạy như PID, GUID hay đường dẫn cụ
thể. Ví dụ: `TAO_TIEN_TRINH:certutil.exe` (tạo tiến trình certutil), `MO_BO_NHO:lsass.exe:DAY_DU` (mở bộ nhớ lsass.exe
với toàn quyền), `TAO_FILE:*.dmp`, `SUA_REGISTRY:Run`. Các ký hiệu giống nhau đứng liền nhau được gộp lại. Chỉ giữ Event
1, 3, 11, 12, 13, 14 và Event 10 nhắm vào lsass.exe. Nhóm không dùng trường `RuleName` mà cấu hình Sysmon gắn sẵn cho sự
kiện: trường này thường đã ghi tên kỹ thuật ATT&CK, nên dùng nó chẳng khác gì nhìn đáp án.

Mẫu chuỗi (`models/mau_chuoi.json`) học từ chuỗi ký hiệu của log tấn công có nhãn (mục 2.6.3), cộng một "lớp bình
thường" học từ log không có tấn công. Gọi *g* là một đoạn gồm 1, 2 hoặc 3 ký hiệu liền nhau. Với mỗi kỹ thuật *k*:

f_k(g) = (số chuỗi huấn luyện của k có chứa g) / (số chuỗi huấn luyện của k)                         (2.1)

f_bt(g) = (số cửa sổ log bình thường có chứa g + 0,5) / (số cửa sổ log bình thường + 1)              (2.2)

s_k(g) = ρ · f_k(g) / (ρ · Σ_j f_j(g) + f_bt(g))                                                    (2.3)

Trong đó ρ = 0,01 là tỉ lệ gốc, thể hiện giả định rằng một cửa sổ tấn công hiếm hơn nhiều so với một cửa sổ bình
thường. Công thức (2.3) có dạng định lý Bayes: s_k(g) ước lượng khả năng đoạn g thuộc kỹ thuật k thay vì thuộc hoạt
động bình thường. Một đoạn xuất hiện nhiều trong log bình thường (f_bt lớn) sẽ bị kéo điểm xuống. Hai hằng số 0,5 và 1
ở (2.2) là làm trơn, để đoạn chưa từng gặp trong log bình thường không làm phép chia mất ý nghĩa. Chuỗi của một phiên
được chấm theo cửa sổ trượt 6 ký hiệu; điểm của phiên cho kỹ thuật k là điểm cao nhất trên mọi cửa sổ và mọi đoạn trong
cửa sổ đó:

S_k = max trên các cửa sổ W, max trên các đoạn g thuộc W của s_k(g)                                  (2.4)

Agent lấy tối đa 3 kỹ thuật có điểm cao nhất làm ứng viên. Nếu điểm cao nhất nhỏ hơn 0,5, phiên được coi là BÌNH
THƯỜNG và dừng ở bước 2; chỉ những ứng viên đạt 0,5 mới được xét tiếp. Ngoài điểm số, mẫu chuỗi còn lưu bảng "ký hiệu
nào hay đứng sau ký hiệu nào" cho từng kỹ thuật. Khi kết luận ở chế độ không SLM, agent dùng bảng này để gợi ý bước tiếp
theo kẻ tấn công hay làm (ví dụ sau `MO_BO_NHO:lsass.exe:DAY_DU` thường là `TAO_FILE:*.dmp`). Gợi ý này chỉ để người phân tích tham khảo,
không ảnh hưởng tới kết luận. Có thêm một luật phụ cho thư mục Startup, nhưng luật này mặc định tắt và tắt trong mọi số
đo chính thức, vì nó được thiết kế sau khi đã xem bộ thử.

**Bước 3 – Dấu vết bắt buộc.** Với từng ứng viên đạt ngưỡng, agent chạy truy vấn SQL dấu vết bắt buộc (đã liệt kê ở mục
2.1.2) trên các sự kiện của phiên trong DuckDB (`src/dau_vet.py`). Một kỹ thuật được coi là "đủ dấu vết" khi mọi dấu vết
trong danh sách của nó đều tìm thấy ít nhất một sự kiện; hiện mỗi kỹ thuật có một dấu vết. Nếu không ứng viên nào đủ
dấu vết, phiên được ghi CHƯA XÁC NHẬN để chờ thêm sự kiện, và SLM không được gọi.

**Bước 4 – Vòng lặp điều tra.** Vòng lặp do nhóm tự viết (`src/dieu_tra.py`), gọi thẳng API của Ollama, không dùng
framework. Ở lượt đầu, SLM nhận danh sách ứng viên, điểm khớp chuỗi và khoảng 30 dòng log quanh các sự kiện nghi vấn.
SLM không được báo trước phiên có đủ dấu vết hay không, mà phải tự gọi công cụ để biết. Mỗi lượt, SLM trả về một JSON
gồm lời giải thích ngắn (`giai_thich`, tối đa 300 ký tự), tên hành động và tham số. Khuôn JSON được ép bằng tham số
`format` của Ollama (mục 2.3.1).

*Bảng 2.4. Năm công cụ của vòng lặp điều tra*

| Công cụ | Python làm gì |
|---|---|
| `tra_event_id(id)` | Trả ý nghĩa của Event ID từ bảng tra viết sẵn |
| `tra_mitre(ma)` | Trả tên, mô tả, dấu vết bắt buộc và hoạt động hợp lệ dễ nhầm của kỹ thuật |
| `lay_log_quanh(thoi_diem, phut)` | Lấy thêm sự kiện cùng máy, cùng `LogonId` trong khoảng ± phút (kèm PowerShell 4104 cùng máy), đánh số dòng tiếp theo |
| `kiem_dau_vet(ma)` | Chạy dấu vết bắt buộc của kỹ thuật trên phiên, cho biết dấu vết nằm ở dòng nào |
| `ket_luan(ma, bang_chung)` | Kết thúc với một mã ứng viên (hoặc BINH_THUONG) và 1–3 số dòng bằng chứng, nếu qua kiểm chứng |

Vòng lặp chạy tối đa 6 lượt. Các cơ chế tự chặn lỗi được thêm sau khi chạy thật với phi4-mini:

- SLM gọi lại đúng một hành động đã gọi thì hành động đó bị khóa, gỡ khỏi danh sách được phép trong khuôn JSON.
- Hai lượt cuối chỉ được gọi `ket_luan`, bắt buộc có mã và số dòng bằng chứng.
- Nếu SLM kết luận BINH_THUONG trong khi DuckDB xác nhận phiên đủ dấu vết, agent hỏi lại một lần kèm các dòng dấu vết;
  SLM phải nêu được hoạt động hợp lệ cụ thể hoặc chuyển sang kết luận một mã. Nếu SLM vẫn giữ BINH_THUONG, phiên được
  ghi CHƯA XÁC NHẬN để người phân tích xem lại, không bị giấu đi.

Hết 6 lượt mà chưa có kết luận qua kiểm chứng thì phiên được ghi CHƯA XÁC NHẬN; Ollama lỗi thì ghi riêng là SLM LỖI. Ở
chế độ không SLM, bước 4 được thay bằng quy tắc "chọn ứng viên có điểm cao nhất trong số các ứng viên đủ dấu vết", rồi
vẫn đi qua bước 5.

**Bước 5 – Kiểm chứng.** Một kết luận chỉ được chấp nhận khi thỏa đồng thời ba điều kiện:

1. mã kỹ thuật nằm trong danh sách ứng viên của bước 2;
2. phiên đủ dấu vết bắt buộc của kỹ thuật đó (bước 3);
3. các dòng bằng chứng mà SLM dẫn ra có thật trong log và đúng là dòng dấu vết.

Nếu không đạt, agent trả lại lý do cho SLM. Trường hợp SLM chọn đúng mã nhưng dẫn sai dòng, agent chỉ ra luôn các dòng
dấu vết đúng. Đây là cách agent tự phát hiện lỗi của chính nó mà không cần người can thiệp, đúng yêu cầu giảng viên hướng dẫn đặt ra
khi duyệt đề cương. Ví dụ ở kịch bản Dumpert (mục 3.4.7), SLM bị từ chối ở lượt 5 và sửa lại đúng ở lượt 6.

**Bước 6 – Cảnh báo.** Bước này chỉ bật khi demo, chạy sau khi đã có kết luận. SLM được gọi thêm một lần để viết giải
thích và đề xuất ứng phó, chỉ dựa trên các dòng bằng chứng đã qua kiểm chứng. Bước 6 không làm thay đổi kết luận và
không bật khi đo chính thức.

**Phát hiện sớm và nối chuỗi tấn công.** Ở chế độ phát lại và theo dõi trực tiếp, sự kiện được nạp dần theo thời gian.
Sau mỗi đợt, 6 bước chạy lại trên các phiên vừa có sự kiện mới, nên agent có thể kết luận ngay khi phiên mới có vài sự
kiện đầu. Khi một phiên đã có kết luận, agent đặt mốc, và các sự kiện đến sau mốc được xét như một đoạn mới; nhờ vậy
một phiên dài có thể có nhiều kết luận. Các kết luận trên cùng một máy, cách nhau không quá 60 phút, được nối thành
chuỗi tấn công theo các giai đoạn ở mục 1.3.3 (`src/chuoi_tan_cong.py`). Cùng một kỹ thuật lặp lại trong vòng 300 giây
được gộp thành một bước; quy tắc gộp này chỉ ảnh hưởng tới cách hiển thị, không thêm hay bớt kết luận nào.

### 2.5.3. Cách đo kết quả

Agent được đo theo đơn vị phiên (`src/danh_gia.py`), với các định nghĩa ở Bảng 2.5.

*Bảng 2.5. Định nghĩa các loại kết quả khi đo*

| Ký hiệu | Định nghĩa |
|---|---|
| TP | Phiên tấn công được KẾT LUẬN đúng mã kỹ thuật |
| FN | Phiên tấn công còn lại: dừng ở bước 2, chưa xác nhận, SLM lỗi, hoặc kết luận sai mã |
| FP | Phiên log bình thường bị KẾT LUẬN, cộng phiên tấn công bị KẾT LUẬN sai mã |

Precision = TP / (TP + FP)                                                                           (2.5)

Recall = TP / (TP + FN)                                                                              (2.6)

F1 = 2 · Precision · Recall / (Precision + Recall)                                                   (2.7)

Tỷ lệ báo nhầm = số phiên log bình thường bị KẾT LUẬN / tổng số phiên log bình thường                  (2.8)

Phiên trong file tấn công không được gán nhãn thì không tính vào chỉ số, vì file tấn công có thể lẫn hoạt động bình
thường. Ngoài các chỉ số trên, agent còn được đo thời gian xử lý trung bình mỗi phiên và độ sớm (số sự kiện tính từ đầu
phiên đến khi đủ điều kiện kết luận đúng). Độ sớm không đo ở chế độ vòng lặp điều tra, vì chạy lại cả vòng lặp sau mỗi
sự kiện mới quá chậm trên CPU khi đo số lượng lớn. Mẫu thử nhỏ, nên kết quả chính kèm khoảng tin cậy 95% theo phương
pháp Wilson.

Bốn cách được so trên cùng các phiên: (1) Sigma/Hayabusa, dựa trên luật, không học; (2) không SLM, gồm bước 2, 3 và 5;
(3) vòng lặp điều tra với phi4-mini gốc; (4) vòng lặp điều tra với phi4-mini sau fine-tune. Ngoài ra, bốn SLM thuộc bốn
họ khác nhau được so với nhau ở chế độ hỏi SLM một lần, trên cùng bộ thử.

Quy trình đo được giữ tách bạch: mọi thay đổi chỉ được thử trên bộ phát triển. Khi đủ điều kiện, cấu hình được khóa
bằng một tag trong kho mã nguồn (`khoa-do-cuoi-tuan8`), rồi đo bộ thử và log máy lạ thứ hai đúng một lần. Sau khi xem
kết quả, nhóm không chỉnh lại cấu hình. Bộ thử từng được đo ở tuần 5–6 với cấu hình cũ, nên không hoàn toàn "chưa
thấy"; phần dữ liệu thật sự chưa ai xem trước lần đo cuối chỉ có log máy lạ thứ hai.

### 2.5.4. So sánh với công cụ dựa trên luật (Sigma/Hayabusa)

Để có đối chứng, nhóm chạy Hayabusa [15], một công cụ áp bộ luật Sigma [11] trực tiếp lên file log Windows, trên cùng dữ liệu đã dùng cho agent. Cảnh báo của Hayabusa được ghép với từng
phiên của agent theo bộ ba (tên file, Event ID, thời điểm `UtcTime` gốc trong EventData). Nhóm không dùng `RecordID`,
vì hai hệ thống đọc trường này từ hai chỗ khác nhau trong file EVTX, cũng không dùng cột thời gian mặc định của
Hayabusa, vì cột đó là thời điểm ghi log chứ không phải `UtcTime` thật của sự kiện. Một phiên chỉ được tính là phát
hiện đúng khi Hayabusa có cảnh báo đúng mã kỹ thuật, so khớp qua nhãn `MitreTags` của luật, chứ không chỉ "có cảnh báo
bất kỳ". Sigma không được chỉnh theo dữ liệu nào của nhóm; vì vậy bảng chính chỉ tính các file chưa dùng để chỉnh agent,
để so sánh công bằng giữa hai bên.

### 2.5.5. Fine-tune SLM

Dữ liệu fine-tune được sinh từ log huấn luyện Splunk Attack Data (`src/sinh_du_lieu_finetune.py`), không lấy từ bộ phát
triển, bộ thử hay log chuỗi T1. Với mỗi file có nhãn, chương trình chạy lại bước 1–3 để có đúng danh sách ứng viên và
các dòng log như khi agent chạy thật. Đầu vào của mỗi mẫu là câu hỏi ở bước kết luận; đáp án là một JSON gồm mã kỹ thuật
và số dòng bằng chứng. Kết quả thu được 60 mẫu tấn công phủ cả 8 kỹ thuật: T1059.001 24 mẫu, T1021.001 7, T1053.005 7,
T1547.001 7, T1105 6, T1003.001 5, T1070.001 3, T1136.001 1.

Bộ dữ liệu không có mẫu BINH_THUONG. Bản đầu từng gán BINH_THUONG cho các phiên đủ dấu vết nhưng không khớp chuỗi tấn
công đã biết. Khi kiểm tra lại, các phiên này lẫn cả tấn công thật (mimikatz đọc lsass, cài Invoke-AtomicRedTeam) và
rất nhiều lệnh `-EncodedCommand`, nên nhóm bỏ. Log bình thường của nhóm lại gần như không có phiên nào đủ dấu vết (log
của Dũng: 1/353 phiên), nên không lấy thêm được mẫu.

Mô hình được fine-tune bằng QLoRA 4-bit (mục 2.4.2) trên Phi-4-mini-instruct, với LoRA hạng r = 16, alpha = 32, gắn vào
các lớp `qkv_proj`, `o_proj`, `gate_up_proj`, `down_proj`; 3 epoch, learning rate 2e-4, trên GPU Tesla T4 của Google
Colab. Sau khi huấn luyện, adapter được gộp vào mô hình gốc, chuyển sang GGUF lượng tử hóa Q4_K_M, rồi nạp vào Ollama
với tên `phi4mini-tuan8`. Mô hình được fine-tune theo định dạng hỏi một lần, nên khi dùng trong vòng lặp điều tra,
định dạng câu hỏi khác với lúc huấn luyện. Số liệu huấn luyện (loss, thời gian, VRAM) trình bày ở mục 3.4.3.

### 2.5.6. Hướng đã thử và bỏ: tầng rộng

Bản thiết kế tuần 2 có hai tầng. Tầng rộng nhận diện, không kiểm chứng, 144 kỹ thuật Windows có log Sysmon/PowerShell
trong Splunk Attack Data (79 kỹ thuật có từ 3 file trở lên). Tầng sâu là 8 kỹ thuật có kiểm chứng dấu vết đầy đủ. Sau
nhận xét của giảng viên hướng dẫn sau tuần 4, nhóm bỏ tầng rộng để tập trung vào câu hỏi cốt lõi: SLM có giúp phát hiện
tốt hơn luật và dấu vết hay không. Từ đó, nhóm chỉ làm sâu và kiểm chứng kỹ 8 kỹ thuật.

## 2.6. Dữ liệu

### 2.6.1. Nguồn dữ liệu

*Bảng 2.6. Các nguồn dữ liệu và mục đích sử dụng*

| Nguồn | Nội dung | Dùng để |
|---|---|---|
| Splunk Attack Data [13] | Log Sysmon/PowerShell của các kỹ thuật tấn công đã mô phỏng, có nhãn ATT&CK | Huấn luyện mẫu chuỗi; sinh dữ liệu fine-tune |
| EVTX-ATTACK-SAMPLES [1] | File `.evtx` mẫu của nhiều kỹ thuật tấn công | Bộ thử cố định, tách riêng khỏi huấn luyện |
| Atomic Red Team [10] chạy trên máy ảo DACN-LAB, cộng các lệnh gõ tay | Tấn công do nhóm tự tạo | Bộ phát triển |
| Máy của 3 thành viên | Log dùng máy hằng ngày, Sysmon và Script Block Logging theo cùng một cấu hình | Học lớp bình thường; bộ phát triển; đo báo nhầm |
| Laptop của một người ngoài nhóm (máy lạ thứ hai) | 1.332 phiên trong 8 ngày | Chỉ để đo báo nhầm ở lần đo cuối |
| Log chuỗi T1 (máy ảo DACN-LAB) | 62 sự kiện theo một kịch bản tấn công nhiều giai đoạn | Thử nối chuỗi và demo |

Đề cương dự kiến dùng thêm OTRF Security Datasets. Thực tế ở tuần 2 nhóm chỉ đọc phần metadata của kho này để đếm độ
phủ kỹ thuật, không tải và không dùng log nào của OTRF.

### 2.6.2. Gán nhãn và sinh ký hiệu

Mỗi sự kiện Sysmon hoặc PowerShell được đổi thành một ký hiệu ngắn mang tên hành động và tên tiến trình hoặc tài nguyên
liên quan (mục 2.5.2, bước 2). Nhãn kỹ thuật của một file log được gán theo cây tiến trình: tiến trình gốc nào có sự
kiện khớp dấu hiệu của một kỹ thuật thì toàn bộ chuỗi ký hiệu của cây đó được gán nhãn kỹ thuật ấy. Danh sách file và
nhãn lưu trong `data/nhan-file.csv`. Việc gán nhãn đọc trực tiếp lệnh và sự kiện thật trong từng file, không lấy từ kết
quả mà agent trả về.

### 2.6.3. Dữ liệu huấn luyện

Từ 64 file Splunk Attack Data có nhãn, 45 file cho ra chuỗi dùng được, tổng cộng 292 chuỗi. Sau khi bỏ các chuỗi trùng
nhau trong cùng một file còn 128 chuỗi, phân bố như Bảng 2.7.

*Bảng 2.7. Dữ liệu huấn luyện mẫu chuỗi*

| Kỹ thuật | Số file | Số chuỗi |
|---|---|---|
| T1003.001 | 3 | 15 |
| T1021.001 | 8 | 11 |
| T1053.005 | 7 | 15 |
| T1059.001 | 16 | 54 |
| T1070.001 | 2 | 3 |
| T1105 | 5 | 14 |
| T1136.001 | 1 | 3 |
| T1547.001 | 3 | 13 |

Hai kỹ thuật T1070.001 và T1136.001 chỉ có 3 chuỗi huấn luyện, nên số đo liên quan tới hai kỹ thuật này chưa đáng tin.
Lớp bình thường học từ 603 phiên đầu (60%) trong log bình thường của máy Thiên, cắt thành 6.608 cửa sổ. Lớp này chỉ
đếm những đoạn ký hiệu từng xuất hiện trong chuỗi tấn công; vì vậy file mô hình đưa lên GitHub không mang tên tiến
trình riêng của máy dùng để thu log.

### 2.6.4. Bộ phát triển

Vì không được đụng vào bộ thử khi còn đang chỉnh code, nhóm tự tạo dữ liệu tấn công trên máy ảo DACN-LAB (Windows 11
Enterprise LTSC, Sysmon 15.22, cùng cấu hình Sysmon với máy thật). Bộ phát triển chính gồm 21 test hợp lệ của Atomic
Red Team: T1136.001 ×4, T1547.001 ×5, T1053.005 ×5, T1059.001 ×4, T1105 ×3. Khi chạy, có 6/27 test bị Windows Defender
chặn. Nhóm phát hiện công cụ chạy test tự sinh thêm tiến trình `hostname.exe` rồi `whoami.exe` ở đầu mọi phiên, làm
điểm so khớp chuỗi cao giả tạo, nên đã lọc bỏ hai sự kiện này khỏi bản sao log dùng để đo. Ngoài ra, nhóm gõ tay thêm 14
lệnh ở tuần 6 để so sánh cách gọi trực tiếp công cụ hệ thống với cách gọi qua cmdlet PowerShell, và 24 lệnh ở tuần 7 để
thử huấn luyện lại mô hình với các phiên ngắn.
Phần log bình thường của bộ phát triển gồm 3.099 phiên, từ log của Dũng (2.573 phiên) và log tuần 1 của Thiên (526
phiên). Vì đã dùng để chỉnh agent, bộ phát triển chỉ dùng để so sánh các cách làm với nhau, không dùng để báo cáo hiệu
năng.

### 2.6.5. Bộ thử cố định và log máy lạ

Bộ thử (`data/bo-thu.csv`) lấy từ EVTX-ATTACK-SAMPLES và giữ tách biệt hoàn toàn khỏi dữ liệu huấn luyện. Hai file từng
được dùng trong lúc phát triển đã bị tách khỏi bảng chính: Dumpert (dùng chạy thử và sửa code tuần 4–5) và SharpRDP
(dùng khi thiết kế ký hiệu ngày 28/10, tuần 3). Sau khi tách, bộ thử còn 29 phiên tấn công có nhãn, thuộc 19 file. Phần log bình
thường của bộ thử gồm 3.290 phiên: Thiên tuần 3 (807), Thiên tuần 4 (1.704) và máy Khôi 7 ngày (779). Log của Dũng
không được tính vào bảng chính vì đã dùng để chỉnh dấu vết bắt buộc. Một số nhãn trong bộ thử còn đáng nghi và được ghi
chú riêng trong `data/bo-thu.csv`.

Log máy lạ thứ hai thu từ laptop Windows của một người ngoài nhóm, chạy Sysmon cùng cấu hình từ 25/11 đến 3/12/2026,
gồm 1.332 phiên. Log này chỉ dùng để đo báo nhầm ở lần đo cuối, không dùng để học hay chỉnh agent. Trong tài liệu của
nhóm, máy này chỉ được gọi là "máy lạ thứ hai", không ghi tên chủ máy.