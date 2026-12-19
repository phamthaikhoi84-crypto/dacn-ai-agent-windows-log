# Chương 3. Kết quả thực nghiệm

Chương này trình bày thiết kế của hệ thống (3.1), môi trường cài đặt (3.2), giao diện (3.3) và các kết quả đo (3.4).
Mọi số liệu trong mục 3.4 lấy từ các file kết quả trong thư mục `docs/ket-qua/` của kho mã nguồn. Mỗi bảng ghi rõ
bảng đó đo trên bộ dữ liệu nào và với cấu hình nào.

## 3.1. Thiết kế hệ thống

Hồ sơ thiết kế gồm bốn sơ đồ UML: ca sử dụng, hoạt động, tuần tự và thành phần. Mã nguồn của các sơ đồ nằm trong
`docs/bao-cao/uml/`.

### 3.1.1. Sơ đồ ca sử dụng

Sơ đồ ca sử dụng của hệ thống được trình bày tại Hình 3.1.

![Sơ đồ ca sử dụng](uml/01-ca-su-dung.png)

*Hình 3.1. Sơ đồ ca sử dụng của hệ thống*

Hệ thống có hai tác nhân. Chuyên viên phân tích SOC dùng agent theo ba cách: quét file `.evtx` đã xuất, phát lại log
theo thời gian, và theo dõi trực tiếp máy đang chạy. Kết quả được xem trên giao diện. Nhóm phát triển huấn luyện mẫu
chuỗi hành vi, fine-tune SLM và đo đánh giá. Cả ba cách chạy agent và việc đo đánh giá đều gồm ca "Phát hiện kỹ thuật
tấn công", tức quy trình 6 bước (mục 2.5.2). Ca "Điều tra bằng SLM" là phần mở rộng của ca này, vì chỉ chạy khi bật
chế độ vòng lặp điều tra. Hai hệ thống bên ngoài là Windows (nguồn log Sysmon và PowerShell 4104) và Ollama (chạy SLM
trên chính máy phân tích).

### 3.1.2. Sơ đồ hoạt động

Quy trình xử lý một phiên qua sáu bước được minh họa tại Hình 3.2.

![Sơ đồ hoạt động](uml/02-hoat-dong-6-buoc.png)

*Hình 3.2. Sơ đồ hoạt động của quy trình 6 bước trên một phiên*

Mỗi phiên kết thúc ở một trong bốn trạng thái: BÌNH THƯỜNG, CHƯA XÁC NHẬN, SLM LỖI hoặc KẾT LUẬN. Chỉ có một đường đi
tới KẾT LUẬN, đó là qua bước 5 kiểm chứng do Python thực hiện, ở cả chế độ có SLM lẫn không SLM. Khi một kết luận bị
từ chối, lý do được trả lại cho SLM để điều tra tiếp trong các lượt còn lại. Bước 6 (viết cảnh báo) chỉ chạy sau khi
đã có kết luận, nên không làm thay đổi kết luận.

### 3.1.3. Sơ đồ tuần tự của vòng lặp điều tra

Luồng trao đổi giữa SLM và các công cụ trong vòng lặp điều tra được thể hiện tại Hình 3.3.

![Sơ đồ tuần tự](uml/03-tuan-tu-dieu-tra.png)

*Hình 3.3. Sơ đồ tuần tự của vòng lặp điều tra (bước 4 và 5)*

Ở mỗi lượt, `dieu_tra.py` gửi toàn bộ hội thoại cho Ollama kèm khuôn JSON. Khuôn này chỉ cho phép những hành động
còn được dùng: hành động bị gọi lặp sẽ bị khóa, còn hai lượt cuối chỉ được gọi `ket_luan`. Hai công cụ `tra_event_id`
và `tra_mitre` đọc bảng tra viết sẵn trong code. Hai công cụ `lay_log_quanh` và `kiem_dau_vet` truy vấn DuckDB.
Công cụ `ket_luan` chạy bước kiểm chứng: nếu không đạt, SLM nhận lại lý do kèm các dòng dấu vết đúng.

### 3.1.4. Sơ đồ thành phần

Cấu trúc các thành phần và mối liên hệ giữa những module chính được thể hiện tại Hình 3.4.

![Sơ đồ thành phần](uml/04-thanh-phan.png)

*Hình 3.4. Sơ đồ thành phần*

Lõi phát hiện gồm các module Python do `agent.py` điều phối. Ba cửa vào là `dacn.py` (dòng lệnh), `theo_doi.py`
(theo dõi trực tiếp) và `danh_gia.py` (đo đánh giá); cả ba đều gọi cùng một hàm xử lý phiên của `agent.py`. Nhờ vậy số
đo của `danh_gia.py` là số đo của chính đoạn code chạy thật. Log được chuẩn hóa vào bảng `su_kien` của DuckDB. SLM
được gọi qua Ollama REST API tại `localhost:11434`, nên log không rời khỏi máy. Fine-tune (Google Colab) và
Hayabusa/Sigma nằm ngoài luồng phát hiện: fine-tune tạo ra mô hình `phi4mini-tuan8` cho Ollama, còn Hayabusa/Sigma là
đường nền để so sánh.

## 3.2. Cài đặt và môi trường thực nghiệm

Cấu hình phần cứng, phần mềm, mô hình và nguồn thu log của môi trường thực nghiệm được trình bày tại Bảng 3.1.

*Bảng 3.1. Môi trường thực nghiệm*

| Thành phần | Cấu hình |
|---|---|
| Máy chạy agent và đo | Máy tính xách tay, Intel Core Ultra 7 255H, RAM 32 GB; SLM chạy hoàn toàn trên CPU |
| Hệ điều hành | Windows 11 Pro |
| Phần mềm | Python 3.14.3, DuckDB 1.5.6, thư viện `evtx` đọc file log, Ollama 0.40.21 (phiên bản kiểm tra ngày 9/12/2026), Streamlit 1.68.0 (giao diện) |
| Mô hình ngôn ngữ | `phi4-mini:latest` (Phi-4-mini, 3,8 tỷ tham số, GGUF Q4_K_M); `phi4mini-tuan8:latest` (bản fine-tune, cùng định dạng); so sánh thêm `qwen3:4b-instruct-2507-q4_K_M`, `llama3.2:3b`, `gemma3:4b` |
| Thu log | Sysmon với cấu hình chung `config/sysmonconfig-dacn.xml`, PowerShell Script Block Logging (Event ID 4104) |
| Máy ảo tạo log tấn công | máy ảo thử nghiệm: Windows 11 Enterprise LTSC, Sysmon 15.22, cùng cấu hình Sysmon |
| Fine-tune | Google Colab, GPU Tesla T4 (khoảng 15 GB VRAM) |

Mã nguồn đặt trong kho GitHub riêng của nhóm (`src/`). Cửa vào chung `src/dacn.py` có năm chế độ: `quet` (quét file
log), `phat-lai` (phát lại theo thời gian), `theo-doi` (theo dõi trực tiếp), `danh-gia` (đo trên bộ thử) và `chuoi`
(nối chuỗi tấn công). Mỗi lần quét có thể xuất báo cáo `bao_cao.json` và `bao_cao.md` (tham số `--bao-cao`), kèm bằng
chứng của từng phiên. Giao diện ở mục 3.3 đọc chính file báo cáo này.

Cấu hình dùng cho lần đo chính thức được đánh dấu bằng tag `khoa-do-cuoi-tuan8` trong kho mã nguồn: mẫu chuỗi
`mau_chuoi.json` (sha256 bắt đầu bằng `4255be121581`), ngưỡng điểm 0,5, tối đa 3 ứng viên, vòng lặp điều tra tối đa 6
lượt, luật Startup tắt.

## 3.3. Giao diện

### 3.3.1. Mục tiêu xây dựng giao diện

Giao diện được xây dựng bằng Python và Streamlit trong tệp `src/giao_dien.py`, nhằm hỗ trợ người dùng tương tác với hệ thống phân tích Windows Event Log mà không cần trực tiếp nhập lệnh Python. Người dùng có thể tải tệp `.evtx`, lựa chọn chế độ phân tích, thực hiện quét và theo dõi kết quả. Giao diện đóng vai trò lớp tương tác, hiển thị báo cáo do chương trình phân tích tạo ra, không thay thế các thành phần phát hiện và điều tra cốt lõi.

### 3.3.2. Các chức năng chính

Giao diện hỗ trợ tải tệp log `.evtx`, lựa chọn chế độ phân tích không sử dụng SLM hoặc chế độ Agent có vòng lặp điều tra. Người dùng có thể thiết lập số lượt điều tra tối đa, tùy chọn tạo cảnh báo và bắt đầu quét.

Tab Báo cáo mẫu cho phép người dùng lựa chọn và đọc các báo cáo có sẵn để tham khảo cách trình bày kết quả phân tích. Chức năng này hỗ trợ người dùng làm quen với cấu trúc báo cáo trước khi thực hiện phân tích log mới.

Giao diện lựa chọn tệp log và các tùy chọn quét được minh họa tại Hình 3.5.

![Giao diện quét log](hinh-anh/anh-moi/h1.jpg)

*Hình 3.5. Giao diện lựa chọn tệp log, chế độ vòng lặp điều tra và tùy chọn cảnh báo.*

Sau khi quét, hệ thống hiển thị số sự kiện được xử lý, số phiên hoạt động, số phiên có kết luận, số phiên chưa xác nhận và lỗi SLM. Người dùng có thể chọn từng phiên để xem thông tin chi tiết và kết quả phân tích.
Giao diện cũng cho phép xem các bằng chứng của phiên được chọn và thông tin cảnh báo, gồm kỹ thuật đáng ngờ, giải thích và khuyến nghị kiểm tra.

Kết quả tổng quan lần quét log T1 được trình bày tại Hình 3.6.

![Kết quả tổng quan](hinh-anh/anh-moi/h2.jpg)

*Hình 3.6. Tổng quan lần quét log T1: 62 sự kiện, 7 phiên, một phiên kết luận T1136.001 với điểm 0,989.*

Ở chế độ Agent, giao diện còn hiển thị quá trình điều tra, số lượt thực hiện, thời gian xử lý và kết quả kiểm chứng bằng chứng.

Quá trình SLM điều chỉnh bằng chứng trên log Dumpert được minh họa tại Hình 3.7.

![Quá trình điều tra Dumpert](hinh-anh/anh-moi/h4.jpg)

*Hình 3.7. Trên log Dumpert, bằng chứng L11 ở lượt 5 bị từ chối; Agent điều chỉnh thành L2, L4 và L6 ở lượt 6. Kết quả T1003.001 được xác minh với điểm 0,978.*

Ngoài chức năng quét log, giao diện cung cấp tab Bảng kết quả đồ án để xem số liệu đánh giá thực nghiệm.

Tab Bảng kết quả đồ án hiển thị kết quả đo cuối được minh họa tại Hình 3.8.

![Tab bảng kết quả đo cuối](hinh-anh/anh-moi/h5.jpg)

*Hình 3.8. Tab Bảng kết quả đồ án hiển thị kết quả đo cuối trên bộ thử.*

### 3.3.3. Kết quả kiểm thử giao diện

Giao diện được kiểm thử trên hai tệp log T1 và Dumpert, sử dụng mô hình phi4-mini gốc, tối đa 6 lượt điều tra và bật cảnh báo.

Với log T1, hệ thống xử lý 62 sự kiện, phân thành 7 phiên. Một phiên được kết luận liên quan đến kỹ thuật `T1136.001`, đạt điểm 0,989 sau 5 lượt điều tra trong 86,8 giây. Sáu phiên còn lại không có kết luận tấn công.

Với log Dumpert, hệ thống xử lý 15 sự kiện trong một phiên. Ở lượt 5, dòng L11 bị bộ kiểm chứng từ chối vì không phải dòng dấu vết thực tế. Dựa trên phản hồi này, Agent điều chỉnh sang L2, L4 và L6 ở lượt 6. Các bằng chứng được xác minh và chấp nhận, cho phép hệ thống kết luận `T1003.001` với điểm 0,978 sau 6 lượt, trong 85,0 giây.

Hai trường hợp cho thấy giao diện có thể hiển thị kết quả phân tích và quá trình điều tra. Đặc biệt, thử nghiệm Dumpert minh họa khả năng tiếp nhận phản hồi kiểm chứng, điều chỉnh bằng chứng chưa hợp lệ và chỉ đưa ra kết luận khi các dấu vết được chấp nhận.


## 3.4. Kết quả thực nghiệm

### 3.4.1. Các bộ dữ liệu dùng để đo

Cách gán nhãn và cách tính chỉ số (Precision, Recall, F1, tỷ lệ báo nhầm) đã trình bày ở mục 2.5.3 và 2.6. Kết quả
trong chương này đo trên bốn bộ dữ liệu:

- **Bộ phát triển:** 21 phiên tấn công thuộc 5 kỹ thuật, tạo bằng Atomic Red Team trên máy ảo (đã lọc bỏ các tiến
  trình mà công cụ tự sinh thêm ở đầu phiên), cùng 3.099 phiên bình thường từ nguồn log A và nguồn log B tuần 1. Bộ
  này dùng để chỉnh agent nên chỉ để so sánh các cách làm với nhau, không dùng để báo cáo hiệu năng.
- **Bộ thử cố định:** 29 phiên tấn công từ 19 file của EVTX-ATTACK-SAMPLES, cùng 3.290 phiên bình thường (nguồn log B tuần
  3: 807, nguồn log B tuần 4: 1.704, máy thuộc nguồn log C 7 ngày: 779). Đây là số liệu chính thức. Bộ thử đã được đo ở tuần 5–6 với cấu
  hình cũ; riêng cấu hình khóa chỉ đo một lần, ngày 3/12/2026.
- **Máy lạ thứ hai:** 1.332 phiên bình thường từ laptop của một người ngoài nhóm (25/11 – 3/12/2026). Trước khi đo,
  không thành viên nào xem log này.
- **Log chuỗi T1:** 62 sự kiện do nhóm tự tạo trên máy ảo theo một kịch bản tấn công nhiều giai đoạn. Log này chỉ dùng
  để thử phần nối chuỗi và để demo.

### 3.4.2. So sánh bốn mô hình ngôn ngữ nhỏ

Tuần 6, nhóm chạy cùng một bộ thử với bốn mô hình thuộc bốn họ khác nhau, ở chế độ hỏi SLM một lần (chưa có vòng lặp
điều tra), commit `1c7211a`. Dòng "Không SLM" là agent chỉ dùng luật và dấu vết.

Kết quả so sánh bốn mô hình trên bộ thử tuần 6 được tổng hợp tại Bảng 3.2.

*Bảng 3.2. So sánh bốn SLM trên bộ thử (tuần 6, 29 phiên tấn công, 3.290 phiên bình thường)*

| Chế độ | Phát hiện đúng | Báo nhầm | Thời gian trung bình mỗi lần hỏi SLM |
|---|---|---|---|
| Không SLM | 7/29 (24%) | 19 (0,58%) | – |
| phi4-mini | 6/29 (21%) | 8 (0,24%) | 52 giây |
| qwen3:4b-instruct-2507 | 7/29 (24%) | 13 (0,40%) | 74 giây |
| llama3.2:3b | 6/29 (21%) | 15 (0,46%) | 45 giây |
| gemma3:4b | 6/29 (21%) | 8 (0,24%) | 58 giây |

Không mô hình nào phát hiện được nhiều phiên hơn chế độ không SLM, và không chế độ nào kết luận sai mã kỹ thuật. Các
mô hình làm giảm báo nhầm, nhưng khi xem từng phiên thì phần giảm này chủ yếu do SLM chọn một ứng viên thiếu dấu vết
rồi bị bước kiểm chứng chặn lại, chứ không phải do SLM nhận ra hoạt động bình thường. Ví dụ, ở 9 phiên của phần mềm
Lenovo và Defender trên máy thuộc nguồn log C, phi4-mini đều chọn T1070.001, một ứng viên không có dấu vết. phi4-mini và gemma3 cho
kết quả gần như nhau. Nhóm chọn phi4-mini làm mô hình chính để xây vòng lặp điều tra và để fine-tune.

### 3.4.3. Fine-tune phi4-mini và vòng lặp điều tra trên bộ phát triển

Fine-tune dùng QLoRA 4-bit trên Phi-4-mini-instruct, với 60 mẫu tấn công thuộc 8 kỹ thuật, sinh từ log huấn luyện của
Splunk Attack Data. Tham số huấn luyện: r = 16, alpha = 32, 3 epoch, learning rate 2e-4. Loss trung bình theo epoch
giảm từ 0,342 xuống 0,029 rồi 0,009. Thời gian huấn luyện khoảng 45 phút, VRAM cấp phát cao nhất là 8,74 GB. Adapter
sau khi gộp vào mô hình gốc được chuyển sang GGUF Q4_K_M và nạp vào Ollama với tên `phi4mini-tuan8`. Bộ dữ liệu
fine-tune không có mẫu BÌNH THƯỜNG: các mẫu bình thường lấy được từ log của nhóm có lẫn phiên tấn công thật nên đã bị bỏ.

Kết quả so sánh phi4-mini trước và sau fine-tune trên bộ phát triển được trình bày tại Bảng 3.3.

*Bảng 3.3. phi4-mini trước và sau fine-tune trên bộ phát triển (21 phiên tấn công, 3.099 phiên bình thường)*

| Cách | Đúng | Báo nhầm | Precision | Recall | F1 | Giây/phiên có hỏi SLM |
|---|---|---|---|---|---|---|
| Không SLM (luật + dấu vết) | 12/21 | 0,32% (10) | 0,545 | 0,571 | 0,558 | – |
| Hỏi một lần, phi4-mini gốc | 1/21 | 0,10% (3) | 0,250 | 0,048 | 0,080 | 98,4 |
| Hỏi một lần, fine-tune | 12/21 | 0,29% (9) | 0,571 | 0,571 | 0,571 | 94,2 |
| Vòng lặp, phi4-mini gốc | 11/21 | 0,29% (9) | 0,550 | 0,524 | 0,537 | 133,5 (5,0 lượt) |
| Vòng lặp, fine-tune | 12/21 | 0,26% (8) | 0,600 | 0,571 | 0,585 | 101,8 (5,5 lượt) |
| Sigma (Hayabusa) | 15/21 (2 sai mã) | 5,00% (155) | 0,087 | 0,714 | 0,155 | – |

Fine-tune làm mô hình trả lời đúng định dạng và dám kết luận hơn: ở cùng cách hỏi một lần, số phiên đúng tăng từ 1 lên 12. Các tài liệu phân tích trong giai đoạn phát triển ghi nhận bản fine-tune có hành vi gần với chế độ không SLM ở chế độ vòng lặp. Tuy nhiên, dữ liệu phiên chi tiết của lần đánh giá này hiện không còn đầy đủ để tái kiểm tra tỷ lệ trùng khớp, vì vậy không sử dụng tỷ lệ 3.150/3.152 làm kết quả định lượng. Kết quả bộ thử cố định ở mục 3.4.4 được dùng làm căn cứ đánh giá chính thức.

### 3.4.4. Đo cuối trên bộ thử và so sánh với Sigma

Kết quả đo cuối trên bộ thử với cấu hình khóa được tổng hợp tại Bảng 3.4.

*Bảng 3.4. Đo cuối trên bộ thử, cấu hình khóa (29 phiên tấn công, 3.290 phiên bình thường)*

| Cách | Đúng | Sai mã | Bỏ sót (dừng bước 2 / chưa xác nhận) | Báo nhầm | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| Không SLM (luật + dấu vết) | 7/29 | 0 | 17 / 5 | 0,55% (18) | 0,280 | 0,241 | 0,259 |
| Vòng lặp, phi4-mini gốc | 7/29 | 0 | 17 / 5 | 0,49% (16) | 0,304 | 0,241 | 0,269 |
| Vòng lặp, fine-tune | 6/29 | 0 | 17 / 6 | 0,15% (5) | 0,545 | 0,207 | 0,300 |
| Sigma (Hayabusa) | 15/29 | 1 | 13 không có cảnh báo | 4,53% (149) | 0,091 | 0,517 | 0,155 |

Mẫu thử nhỏ, nên khoảng tin cậy 95% (phương pháp Wilson) còn rộng: recall 7/29 nằm trong khoảng 12–42%, recall 6/29
trong khoảng 10–38%. Khi tính cả các file đã dùng để chỉnh agent (32 phiên tấn công, 5.863 phiên bình thường), thứ tự
các cách vẫn như cũ: Sigma đúng 16/32 với F1 0,098, còn agent có F1 từ 0,239 đến 0,275.

Số phiên phát hiện đúng và vị trí bỏ sót theo từng kỹ thuật được trình bày tại Bảng 3.5.

*Bảng 3.5. Phát hiện đúng theo kỹ thuật trên bộ thử*

| Kỹ thuật | Số phiên | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Sigma | Agent bỏ sót ở đâu |
|---|---|---|---|---|---|---|
| T1003.001 | 6 | 5 | 5 | 4 | 6 | rdrleakdiag thiếu dấu vết; babyshark: bản fine-tune hết lượt |
| T1053.005 | 4 | 2 | 2 | 2 | 2 | thiếu dấu vết |
| T1059.001 | 1 | 0 | 0 | 0 | 0 | thiếu dấu vết |
| T1021.001 | 3 | 0 | 0 | 0 | 0 (1 sai mã) | dừng ở bước 2 |
| T1105 | 4 | 0 | 0 | 0 | 2 | 3 phiên dừng ở bước 2, 1 phiên thiếu dấu vết |
| T1136.001 | 7 | 0 | 0 | 0 | 1 | dừng ở bước 2 |
| T1547.001 | 4 | 0 | 0 | 0 | 4 | dừng ở bước 2 |

Có bốn điểm chính:

1. **Điểm nghẽn nằm ở bước 2.** Trong 22 phiên bị bỏ sót, 17 phiên dừng ngay ở bước so khớp chuỗi vì không ứng viên
   nào đạt ngưỡng 0,5. Ba kỹ thuật T1021.001, T1136.001 và T1547.001 bị bỏ sót toàn bộ. SLM chỉ được gọi sau bước 3,
   nên không cứu được phiên nào trong số này.
2. **SLM không phát hiện thêm phiên nào.** Bản gốc cho kết quả giống hệt chế độ không SLM ở mọi phiên tấn công. Bản
   fine-tune mất một phiên (babyshark): nó chọn T1053.005, ứng viên có điểm cao nhất nhưng thiếu dấu vết, thay vì
   T1003.001, ứng viên đủ dấu vết. Kết luận bị từ chối liên tục cho tới khi hết lượt.
3. **Báo nhầm giảm (18 → 16 → 5) đi qua cùng một cơ chế.** Ở 13 phiên bình thường, bản fine-tune chọn một ứng viên
   thiếu dấu vết; bước kiểm chứng từ chối, hai lượt cuối SLM lặp lại đúng kết luận đó, phiên kết thúc ở trạng thái
   CHƯA XÁC NHẬN. Không lần nào SLM trả lời BÌNH THƯỜNG. Trong ba chế độ của Agent, không có trường hợp nào kết luận sai mã kỹ thuật.
4. **So với Sigma:** Sigma phát hiện đúng nhiều phiên tấn công hơn (15/29 so với 7/29), nhất là ở T1547.001 và T1105, vì mỗi luật Sigma xét
   từng sự kiện riêng lẻ. Đổi lại, Sigma báo nhầm 149 phiên, gấp khoảng 8 lần chế độ không SLM và khoảng 30 lần bản fine-tune, nên F1 của agent cao hơn
   (0,259–0,300 so với 0,155).

Về chi phí: ở chế độ không SLM, agent mất trung bình 0,35 giây cho mỗi phiên. Ở chế độ vòng lặp, mỗi phiên phải hỏi
SLM mất từ 2 đến 2,7 phút trên CPU.

### 3.4.5. Báo nhầm trên máy lạ thứ hai

Trên 1.332 phiên của máy lạ thứ hai, agent báo nhầm 5 phiên ở chế độ không SLM (0,38%), 3 phiên ở vòng lặp với
phi4-mini gốc (0,23%) và 2 phiên ở vòng lặp với bản fine-tune (0,15%). Ở chế độ không SLM, agent xử lý cả 8 ngày log
trong 21 giây. Cả 5 phiên báo nhầm đều là T1059.001: dấu vết của kỹ thuật này khớp chỉ vì dòng lệnh PowerShell có tham
số `-NoProfile` hoặc `-nop`, trong khi lệnh thật chỉ hỏi dung lượng RAM hoặc bản quyền Windows. Một chương trình trên
máy chạy lệnh hỏi RAM theo định kỳ, gây ra 4 trong 5 phiên. Ba phiên #1165, #1222 và #1239 có cùng một lệnh làm bằng
chứng, nhưng SLM kết luận tấn công ở hai phiên và hết lượt ở phiên còn lại. Điều này cho thấy kết quả của SLM phụ thuộc
vào danh sách ứng viên và ngữ cảnh, không phụ thuộc vào việc lệnh đó có hại hay không.

### 3.4.6. Phân tích lỗi theo kỹ thuật và Event ID

Các trường hợp báo nhầm theo kỹ thuật và hoạt động hợp lệ gây ra được tổng hợp tại Bảng 3.6.

*Bảng 3.6. Báo nhầm theo kỹ thuật trên log bình thường chưa dùng để chỉnh (4.622 phiên, gồm bộ thử và máy lạ thứ hai)*

| Kỹ thuật | Event ID của dấu vết | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Hoạt động hợp lệ gây ra |
|---|---|---|---|---|---|
| T1053.005 | 1 (`schtasks /create`) | 10 | 8 | 2 | phần mềm Lenovo tạo tác vụ hẹn giờ |
| T1059.001 | 1 (dòng lệnh PowerShell) | 7 | 6 | 3 | PowerShell `-NoProfile` hỏi thông tin máy; PowerShell ẩn của VS Code |
| T1547.001 | 13 (ghi khóa Run) | 6 | 5 | 2 | Edge, UniKey ghi khóa Run |
| **Tổng** | | **23** | **19** | **7** | |

Toàn bộ báo nhầm nằm ở ba kỹ thuật có dấu vết là Event 1 (tạo tiến trình) hoặc Event 13 (ghi registry). Ở các kỹ
thuật này, phần mềm hợp lệ sinh ra đúng loại sự kiện mà kỹ thuật tấn công để lại. Dấu vết dựa trên Event 10 (đọc bộ
nhớ lsass) không gây báo nhầm nào. Về phía SLM, bước kiểm chứng từ chối kết luận 17 lượt ở bản gốc và 40 lượt ở bản
fine-tune. Lỗi chính là chọn một ứng viên thiếu dấu vết (8 lượt ở bản gốc, 34 lượt ở bản fine-tune), nhất là T1070.001
và T1003.001. Điều này khớp với việc bản fine-tune gần như bỏ qua công cụ `kiem_dau_vet`.

### 3.4.7. Theo dõi trực tiếp

Chế độ theo dõi trực tiếp đọc kênh Sysmon và PowerShell 4104 của chính máy đang chạy, chu kỳ 3 giây. Nhóm chạy chế độ
này liên tục 21,1 giờ trên máy thuộc nguồn log C (26/11/2026), ở chế độ không SLM, có bật luật Startup. Đây là cấu hình của tuần 7,
không phải cấu hình khóa. Trong thời gian đó, agent đọc 16.581 sự kiện Sysmon và 59 sự kiện 4104, theo dõi 502 phiên,
và đưa ra đúng 1 kết luận: chính lần thử ghi file vào thư mục Startup có chủ đích, báo sau 7,8 giây. Agent không có
kết luận sai nào trên 501 phiên dùng máy bình thường. Theo quy tắc ba, cận trên của khoảng tin cậy 95% cho tỷ lệ báo
nhầm là khoảng 0,6% số phiên.

Độ trễ từ lúc có bằng chứng tới lúc agent báo dao động 4,9–15,6 giây qua 5 lần báo đúng ở chế độ không SLM (tạo tác vụ
hẹn giờ, ghi khóa Run, ghi file vào Startup). Ở chế độ có SLM (hỏi một lần, tuần 6) mới đo một lần: 23,4 giây. Trong một lần thử, lệnh xóa khóa
Run lúc dọn dẹp bị kết luận nhầm là T1547.001. Lỗi này đã được sửa ở tuần 8: dấu vết T1547.001 giờ chỉ tính thao tác
ghi giá trị (Event 13) vào đúng các khóa tự khởi động mà MITRE liệt kê.

### 3.4.8. Nối chuỗi tấn công

Trên log chuỗi T1 (chế độ không SLM, cấu hình tuần 7), agent nối 7 kết luận thành một chuỗi 6 kỹ thuật trong 4,2
phút: T1070.001, T1105, T1059.001, T1547.001, T1136.001, T1003.001, T1070.001. Chuỗi này khớp đúng thứ tự của kịch bản
cả 7 bước. Agent tự ghi chú bước "đi lùi" từ giai đoạn Xóa dấu vết sang Xâm nhập; ở đây đó là bước xóa log đầu kịch
bản, không phải lỗi. Vì mới có một log chuỗi do nhóm tự tạo, kết quả này chỉ cho thấy phần nối chuỗi chạy đúng, chưa
đo được tỷ lệ đúng.

Kết quả nối chuỗi tấn công trên log T1 được minh họa tại Hình 3.9.

![Kết quả nối chuỗi trên log T1](../hinh/tuan7-k2-chuoi-t1-khong-slm.png)

*Hình 3.9. Chuỗi tấn công agent nối được trên log T1*

### 3.4.9. Demo vòng lặp điều tra

Hai kịch bản demo được chạy với cấu hình khóa, phi4-mini gốc, có bật bước viết cảnh báo. Video có thuyết minh dài 12
phút 40 giây (https://youtu.be/6STfGPau76Q).

- **Log T1:** phiên #1 có ba ứng viên đều đủ dấu vết. Qua 5 lượt (tra Event ID, bị khóa vì gọi lặp, lấy log quanh,
  kiểm dấu vết, kết luận), SLM kết luận T1136.001 với bằng chứng là hai dòng `net user dacntest ... /add`, mất khoảng 90
  giây SLM.
- **Log Dumpert:** ở lượt 5, SLM kết luận T1003.001 nhưng dẫn sai dòng bằng chứng. Bước kiểm chứng từ chối và chỉ ra
  các dòng dấu vết đúng (Event 10 mở bộ nhớ lsass.exe với toàn quyền). Ở lượt 6, SLM sửa lại và kết luận đúng.

Kết quả kết luận và cảnh báo của agent trong quá trình demo được minh họa tại Hình 3.10.

![Lượt 4–5, kết luận và cảnh báo trên log T1](../hinh/demo-t1-2.png)

*Hình 3.10. Kết luận và cảnh báo của agent trên log T1*

Demo cho thấy vòng lặp điều tra chạy đúng thiết kế và bước kiểm chứng bắt được lỗi của SLM mà không cần người can
thiệp. Demo cũng cho thấy các hạn chế: phi4-mini còn phí lượt, mỗi phiên chỉ kết luận một kỹ thuật (phiên T1 còn chứa
T1105, T1003.001 và T1547.001 nhưng agent chỉ báo T1136.001), và câu giải thích do SLM viết còn sai chi tiết nhỏ.

## 3.5. Tổng hợp kết quả

Agent tự viết chạy được trọn quy trình 6 bước trên laptop không có GPU, với ba cách chạy và báo cáo kèm bằng chứng.
Bước kiểm chứng không để xảy ra trường hợp kết luận sai mã kỹ thuật trong ba chế độ Agent. Riêng Sigma (Hayabusa) có một trường hợp sai mã. So với Sigma, agent báo nhầm ít hơn nhiều nhưng bỏ sót
nhiều hơn, và điểm nghẽn là bước so khớp chuỗi. Trên cả bộ phát triển lẫn bộ thử, SLM (gốc hay fine-tune) không phát
hiện thêm được phiên tấn công nào so với luật và dấu vết. Phần cải thiện F1 có được là do báo nhầm giảm qua cơ chế
kiểm chứng và giới hạn lượt. Câu trả lời đầy đủ cho câu hỏi nghiên cứu và các hạn chế được trình bày ở Chương 4.
