# Chương 3. Kết quả thực nghiệm

Chương này trình bày thiết kế của hệ thống (3.1), cách dựng lại hệ thống từ đầu (3.2), giao diện và cách agent hoạt động trên hai file log thật (3.3), rồi đến các kết quả đo (3.4). Bảng chi tiết theo kỹ thuật nằm ở Phụ lục A.

## 3.1. Thiết kế hệ thống

### 3.1.1. Sơ đồ ca sử dụng

Hình 3.1 cho thấy hai nhóm người dùng. Chuyên viên SOC theo dõi trực tiếp một máy, quét file log hoặc phát lại log, rồi xem báo cáo. Nhóm phát triển học mẫu chuỗi, fine-tune SLM và đo trên bộ thử. Mọi cách chạy đều dùng chung một quy trình phát hiện 6 bước; phần điều tra bằng SLM chỉ mở rộng quy trình này và có thể tắt.

![](hinh/so-do-1-ca-su-dung.png){width=14.2cm}

*Hình 3.1. Sơ đồ ca sử dụng*

### 3.1.2. Sơ đồ hoạt động

Hình 3.2 vẽ đường đi của một phiên. Phiên kết thúc ở BÌNH THƯỜNG, CHƯA XÁC NHẬN hoặc KẾT LUẬN; khi Ollama lỗi, phiên được ghi riêng là SLM LỖI. Đường duy nhất tới KẾT LUẬN đi qua bước 5 do Python thực hiện. Ở chế độ không SLM, bước 4 được thay bằng việc chọn ứng viên có điểm cao nhất trong số các ứng viên đủ dấu vết.

![](hinh/so-do-2-hoat-dong.png){height=18.5cm}

*Hình 3.2. Sơ đồ hoạt động trên một phiên*

### 3.1.3. Sơ đồ tuần tự của vòng lặp điều tra

Hình 3.3 vẽ chi tiết bước 4 và bước 5. Mỗi lượt, SLM chỉ trả về một hành động. SLM không chạm vào dữ liệu: Python chạy công cụ, truy vấn DuckDB và đưa kết quả trở lại.

![](hinh/so-do-3-tuan-tu.png){width=15cm}

*Hình 3.3. Sơ đồ tuần tự của vòng lặp điều tra*

### 3.1.4. Sơ đồ thành phần

Hình 3.4 chia hệ thống thành bốn lớp. Giao diện, dòng lệnh, theo dõi trực tiếp và chương trình đo đều gọi cùng một lõi phát hiện, nên số đo ở mục 3.4 là của đúng đoạn mã chạy thật. SLM được gọi qua Ollama tại `localhost`, vì vậy log không rời khỏi máy.

![](hinh/so-do-4-thanh-phan.png){width=16cm}

*Hình 3.4. Sơ đồ thành phần*

## 3.2. Cài đặt và cách dựng lại hệ thống

### 3.2.1. Môi trường

Bảng 3.1 ghi cấu hình máy và phiên bản phần mềm đã dùng khi đo.

*Bảng 3.1. Môi trường thực nghiệm*

| Thành phần | Cấu hình |
|---|---|
| Máy chạy và đo | ThinkPad T16 Gen 4, Intel Core Ultra 7 255H, 32 GB RAM, không dùng GPU |
| Hệ điều hành | Windows 11 Pro |
| Phần mềm | Python 3.14.3, DuckDB 1.5.6, Ollama 0.40.21, Streamlit 1.68.0 |
| SLM | phi4-mini (3,8 tỷ tham số, Q4_K_M) và bản fine-tune cùng định dạng |
| Thu log | Sysmon và PowerShell Script Block Logging (Event ID 4104) |
| Máy ảo tạo tấn công | Windows 11 Enterprise LTSC, Sysmon 15.22 |
| Fine-tune | Google Colab, GPU Tesla T4 |

### 3.2.2. Các bước dựng lại

Người có máy Windows 10 hoặc 11 với 16 GB RAM trở lên có thể dựng lại hệ thống theo sáu bước. Các lệnh chạy trong PowerShell tại thư mục gốc của mã nguồn.

**Bước 1. Bật nguồn log.** Mở PowerShell bằng quyền quản trị, cài Sysmon với cấu hình của nhóm rồi bật ghi nội dung script PowerShell. Bỏ qua bước này nếu chỉ phân tích file log có sẵn.

```powershell
.\Sysmon64.exe -accepteula -i config\sysmonconfig-dacn.xml
$k = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell"
$k = "$k\ScriptBlockLogging"
New-Item $k -Force
Set-ItemProperty $k -Name EnableScriptBlockLogging -Value 1
```

**Bước 2. Cài thư viện và SLM.** Mô hình phi4-mini chỉ cần tải một lần, sau đó chạy không cần Internet.

```powershell
pip install -r requirements.txt
ollama pull phi4-mini
```

**Bước 3. Chuẩn bị dữ liệu.** Tải Splunk Attack Data [17] để học và EVTX-ATTACK-SAMPLES [1] để thử. Log bình thường xuất từ kênh Sysmon của máy dùng hằng ngày, chạy trong cửa sổ PowerShell quyền quản trị:

```powershell
wevtutil epl Microsoft-Windows-Sysmon/Operational binh-thuong.evtx
```

**Bước 4. Học mẫu chuỗi.** Chương trình đọc log có nhãn, đổi thành ký hiệu rồi đếm như công thức (2.1) đến (2.3). Kết quả là một file JSON; mã nguồn của nhóm đã kèm sẵn file này nên có thể bỏ qua bước học. Mã giả của bước này:

```text
với mỗi file log tấn công có nhãn k:
    chuỗi  = đổi_sang_ký_hiệu(gom_theo_cây_tiến_trình(file))
    với mỗi đoạn g dài 1, 2 hoặc 3 ký hiệu trong chuỗi:
        đếm_tấn_công[k][g] += 1
với mỗi cửa sổ 6 ký hiệu của log bình thường:
    đếm_bình_thường[g] += 1 với mọi g từng gặp trong log tấn công
điểm(k, g) = 0,01 × f_k(g) / (0,01 × tổng f_j(g) + f_bt(g))
```

**Bước 5. Chạy.** Lệnh đầu mở giao diện. Hai lệnh sau làm cùng việc bằng dòng lệnh, không có và có SLM.

```powershell
python -m streamlit run src\giao_dien.py
python src\dacn.py quet a.evtx --khong-slm --bao-cao ket-qua
python src\dacn.py quet a.evtx --dieu-tra --canh-bao --bao-cao ket-qua
```

**Bước 6. Kiểm tra.** Quét file Dumpert trong EVTX-ATTACK-SAMPLES ở chế độ không SLM. Kết quả đúng là một phiên, KẾT LUẬN T1003.001 với điểm 0,978. Mã nguồn còn kèm 22 ca kiểm tra tự động cho dấu vết của 8 kỹ thuật, cách gom phiên, các trường hợp kết luận bị từ chối và cách đọc tham số dòng lệnh. Lệnh sau chạy các ca này, không cần Ollama; dòng cuối phải là OK:

```powershell
python -m unittest discover tests
```

### 3.2.3. Cài đặt vòng lặp điều tra và bước kiểm chứng

Vòng lặp theo mẫu ReAct [21]: SLM nêu lý do và chọn một hành động, Python thực hiện rồi trả quan sát. Mã giả dưới đây giữ đúng thứ tự xử lý của mã nguồn:

```text
tin_nhắn = [quy tắc, ứng viên và điểm, tối đa 30 dòng log đánh số]
với lượt = 1 đến 6:
    được_phép = 5 công cụ, trừ công cụ bị khóa
    nếu là 2 lượt cuối:  được_phép = [ket_luan]
    trả_lời = hỏi_SLM(tin_nhắn, khuôn_JSON(được_phép))
    nếu hành động đã gọi trước đó:  khóa công cụ đó, báo cho SLM
    nếu là ket_luan:
        lỗi = kiểm_chứng(mã, dòng_bằng_chứng)
        nếu không có lỗi:  dừng, KẾT LUẬN mã
        ngược lại:         quan_sát = lý do từ chối + các dòng dấu vết đúng
    ngược lại:  quan_sát = Python chạy công cụ
    thêm trả_lời và quan_sát vào tin_nhắn
hết lượt:  CHƯA XÁC NHẬN
```

Bước kiểm chứng gồm ba điều kiện. Đoạn mã sau lược bớt phần ghép câu thông báo:

```python
ly_do = []
if ma not in self.ung_vien:
    ly_do.append("mã không nằm trong danh sách ứng viên")
elif not self.dv[ma]["du"]:
    ly_do.append("phiên thiếu dấu vết bắt buộc")
hop_le = [s for s in so_dong if 1 <= s <= len(self.bang.dong)][:3]
if not hop_le:
    ly_do.append("số dòng bằng chứng không có thật")
elif not ly_do:
    cac_e = [e for s in hop_le for e in self.bang.su_kien[s - 1]]
    if not any(k for _, k in dau_vet_theo_su_kien(self.con, ma, cac_e)):
        ly_do.append("không dòng nào là dòng dấu vết")
```

Cách làm này an toàn hơn hỏi thẳng SLM vì hai lý do. Khuôn JSON chặn ngay lúc sinh chữ nên SLM không thể gọi một công cụ không tồn tại. Điều kiện chấp nhận nằm trong mã Python, không nằm trong lời nhắc, nên SLM không thể tự thuyết phục mình bỏ qua. Đổi lại, nếu dấu vết viết quá rộng thì kết luận sai vẫn lọt qua, như trường hợp T1059.001 ở mục 3.4.5.

### 3.2.4. Quyền của agent và tham số thay đổi được

Bảng 3.2 ghi quyền của agent. Agent chỉ đọc log và viết báo cáo. Hệ thống chưa có lớp riêng chống việc kẻ tấn công cài câu lệnh cho SLM vào nội dung log; các ràng buộc trong bảng giới hạn hậu quả chứ không ngăn được việc này.

*Bảng 3.2. Quyền của agent*

| Việc | Được phép | Ràng buộc trong mã nguồn |
|---|---|---|
| Đọc log của phiên | Có | Cùng máy, cùng lần đăng nhập, tối đa 30 phút quanh mốc; Python viết câu truy vấn |
| Tra Event ID, ATT&CK | Có | Bảng viết sẵn, không truy cập Internet |
| Đề xuất kết luận | Có | Chỉ chọn mã trong ứng viên; phải qua bước 5 |
| Bỏ qua phiên đáng nghi | Không | SLM nói bình thường thì phiên vẫn ghi CHƯA XÁC NHẬN |
| Chạy lệnh, sửa file, chặn tiến trình | Không | Không có công cụ nào làm việc này |
| Gửi log ra ngoài | Không | Chỉ gọi Ollama tại localhost |

Các tham số chính đổi được trên giao diện hoặc bằng tham số dòng lệnh, không phải sửa mã nguồn, như Bảng 3.3. Đổi SLM là dễ nhất: nhóm đã chạy bốn mô hình khác họ mà không sửa dòng mã nào, vì mọi mô hình đều dùng chung khuôn JSON. Khó nhất là thêm kỹ thuật mới, vì phải viết dấu vết và học lại mẫu chuỗi.

*Bảng 3.3. Tham số thay đổi được*

| Tham số | Mặc định | Ảnh hưởng khi đổi |
|---|---|---|
| Mô hình SLM | phi4-mini | Kết quả ở Bảng 3.5 |
| Ngưỡng điểm bước 2 | 0,5 | Thấp hơn thì xét nhiều phiên hơn, báo nhầm tăng (Bảng 3.10) |
| Số ứng viên | 3 | Nhiều hơn thì SLM có nhiều mã để chọn nhầm |
| Số lượt điều tra | 6 | Mỗi lượt thêm khoảng 10 đến 40 giây |

## 3.3. Giao diện và cách agent hoạt động

### 3.3.1. Tổ chức màn hình

Giao diện viết bằng Streamlit, gồm bốn trang: quét log, hồ sơ mẫu, kết quả đo và cách agent làm việc. Giao diện không tự phát hiện gì: nó gọi agent như khi gõ lệnh, đọc file báo cáo rồi trình bày. Khi agent đang chạy, từng lượt điều tra hiện ra ngay lúc SLM trả lời, nên người dùng không phải chờ vài phút trước một màn hình trống. Nút ở góc phải đổi giữa nền sáng và nền tối. Ảnh trong báo cáo chụp ở chế độ in, nên có nền trắng và lược bớt phần trang trí. Cách sử dụng nằm ở Phụ lục B.

### 3.3.2. Quét log T1 không dùng SLM

Log T1 là kịch bản tấn công nhiều giai đoạn nhóm tự tạo trên máy ảo. Hình 3.5 là phần đầu trang kết quả: 62 sự kiện được gom thành 7 phiên, một phiên bị kết luận T1136.001. Khi xét tiếp phần log sau mỗi kết luận, agent nối được chuỗi 7 bước gồm 6 kỹ thuật, đúng thứ tự của kịch bản. Bước đầu tiên là xóa nhật ký vì kịch bản dọn log trước khi bắt đầu.

![](hinh/giao-dien-log-t1.png){width=16cm}

*Hình 3.5. Kết quả quét log T1*

### 3.3.3. Điều tra log Dumpert bằng SLM

Dumpert là công cụ đọc bộ nhớ LSASS để lấy mật khẩu. Trên log này, phi4-mini dùng hết 6 lượt trong 123 giây: hai lượt gọi đúng, một lượt gọi lặp nên bị khóa, một lượt gọi đúng nhưng không có thêm dòng mới, một lượt kết luận bị từ chối và một lượt kết luận được nhận. Hình 3.6 là hai lượt cuối.

![](hinh/giao-dien-dumpert.png){width=15.5cm}

*Hình 3.6. Hai lượt cuối trên log Dumpert*

Ở lượt 5, SLM chọn đúng mã T1003.001 nhưng dẫn dòng L11, là dòng tạo tiến trình chứ không phải dòng đọc bộ nhớ. Python từ chối, in ra các dòng dấu vết đúng là L2, L4, L6, L8 và gợi ý trả lời với [2, 4, 6]. Ở lượt 6, SLM trả lại đúng ba số được gợi ý. Như vậy phần bắt lỗi là của Python; SLM làm theo hướng dẫn chứ chưa tự tìm ra dòng đúng. Nhóm chưa đo trường hợp lời từ chối không kèm đáp án. Câu giải thích của SLM ở lượt 5 còn lẫn chữ vô nghĩa, là lỗi sinh chữ của mô hình nhỏ.

### 3.3.4. SLM gọi công cụ đúng hay sai

Để không chỉ dựa vào một ví dụ, nhóm đếm mọi lượt của 25 phiên có hỏi SLM trong lần đo chính thức (7 phiên tấn công, 18 phiên bình thường). Kết quả ở Bảng 3.4.

*Bảng 3.4. Kết quả từng lượt gọi của SLM*

| Loại lượt | phi4-mini gốc | phi4-mini fine-tune |
|---|---|---|
| Gọi công cụ đúng | 46 | 51 |
| Gọi lặp, bị khóa | 22 | 49 |
| Tham số không đọc được | 7 | 0 |
| Kết luận bị từ chối | 13 | 33 |
| Kết luận được nhận | 23 | 11 |
| **Tổng số lượt** | **111** | **144** |

Bản gốc phí khoảng một phần tư số lượt vì gọi lặp hoặc sai tham số. Bản fine-tune phí một phần ba số lượt vì gọi lặp và gần như không gọi công cụ kiểm dấu vết (1 lần, so với 28 lần của bản gốc), nên 28 trong 33 lần bị từ chối là do chọn mã thiếu dấu vết. Nguyên nhân có thể là dữ liệu fine-tune chỉ dạy bước trả lời cuối, không dạy cách gọi công cụ.

## 3.4. Kết quả thực nghiệm

### 3.4.1. Các bộ dữ liệu dùng để đo

Bốn bộ dữ liệu được dùng cho bốn việc khác nhau:

- **Bộ phát triển:** 21 phiên tấn công tạo bằng Atomic Red Team và 3.099 phiên bình thường. Dùng để chỉnh agent, không dùng để báo cáo hiệu năng.
- **Bộ thử:** 29 phiên tấn công từ 19 file EVTX-ATTACK-SAMPLES và 3.290 phiên bình thường. Đây là số liệu chính.
- **Máy lạ thứ hai:** 1.332 phiên bình thường từ laptop của một người ngoài nhóm, không ai xem trước khi đo.
- **Log T1:** 62 sự kiện, chỉ để thử phần nối chuỗi và minh họa.

### 3.4.2. Vì sao chọn phi4-mini

phi4-mini là mô hình mặc định của agent từ ngày 5/11/2026, trước khi nhóm so bốn mô hình trên bộ thử. Lý do ban đầu là phép thử nhỏ trên CPU ngày 16/10: cùng một câu hỏi về PowerShell, phi4-mini trả lời khá đúng và xong sớm nhất (8,9 giây, so với 9,2 giây của gemma3, 12,5 giây của llama3.2 và 15,9 giây của qwen3). Đến ngày 20/11, nhóm mới so bốn mô hình thuộc bốn họ trên bộ thử, ở chế độ hỏi SLM một lần. Bảng 3.5 là kết quả.

*Bảng 3.5. So sánh bốn SLM ở chế độ hỏi một lần*

| Chế độ | Bắt đúng | Báo nhầm | Giây mỗi lần hỏi |
|---|---|---|---|
| Không SLM | 7/29 | 19 (0,58%) | - |
| phi4-mini | 6/29 | 8 (0,24%) | 52 |
| qwen3 4B | 7/29 | 13 (0,40%) | 74 |
| llama3.2 3B | 6/29 | 15 (0,46%) | 45 |
| gemma3 4B | 6/29 | 8 (0,24%) | 58 |

Không mô hình nào bắt được nhiều hơn chế độ không SLM. phi4-mini và gemma3 cùng có ít báo nhầm nhất, phi4-mini nhanh hơn, nên nhóm giữ phi4-mini. Báo nhầm giảm không phải vì mô hình hiểu log: ở 9 phiên của phần mềm Lenovo và Defender, phi4-mini đều chọn T1070.001, một mã thiếu dấu vết, rồi bị bước kiểm chứng chặn. Chênh lệch 1 phiên bắt đúng là quá nhỏ để xếp hạng bốn mô hình.

Một nghiên cứu độc lập trên log Windows cũng thấy Phi-4-mini tốt hơn Llama-3.2-3B và Qwen2.5-1.5B sau fine-tune [12]. Hạn chế của cách chọn này là phép so nằm trên bộ thử và ở chế độ hỏi một lần; nhóm chưa so bốn mô hình trong vòng lặp điều tra.

Số báo nhầm của chế độ không SLM ở Bảng 3.5 là 19, còn ở các bảng sau là 18. Giữa hai lần đo, dấu vết T1547.001 được sửa để không tính thao tác xóa khóa registry, nên một phiên của máy Thiên không còn bị báo nhầm.

### 3.4.3. Fine-tune trên bộ phát triển

Fine-tune dùng QLoRA 4-bit với 60 mẫu tấn công, 3 epoch (cấu hình ở mục 2.5.5). Loss trung bình giảm từ 0,342 xuống 0,009; huấn luyện mất khoảng 45 phút và dùng tối đa 8,74 GB VRAM. Dữ liệu không có mẫu bình thường vì log của nhóm gần như không có phiên bình thường nào đủ dấu vết để làm mẫu. Bảng 3.6 so mô hình trước và sau.

*Bảng 3.6. phi4-mini trước và sau fine-tune trên bộ phát triển*

| Cách | Bắt đúng | Báo nhầm | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Cấu hình A (không SLM) | 12/21 | 10 (0,32%) | 0,545 | 0,571 | 0,558 |
| Hỏi một lần, bản gốc | 1/21 | 3 (0,10%) | 0,250 | 0,048 | 0,080 |
| Hỏi một lần, fine-tune | 12/21 | 9 (0,29%) | 0,571 | 0,571 | 0,571 |
| Cấu hình B (vòng lặp, bản gốc) | 11/21 | 9 (0,29%) | 0,550 | 0,524 | 0,537 |
| Cấu hình C (vòng lặp, fine-tune) | 12/21 | 8 (0,26%) | 0,600 | 0,571 | 0,585 |

Ở cách hỏi một lần, fine-tune đưa số phiên đúng từ 1 lên 12, vì mô hình đã trả lời đúng định dạng và dám kết luận. Trong vòng lặp, bản fine-tune trùng với cấu hình A ở 3.150 trên 3.152 phiên. Mô hình học được quy tắc có trong dữ liệu là chọn ứng viên đủ dấu vết, chưa học được cách phân biệt tấn công với hoạt động bình thường.

### 3.4.4. Đo trên bộ thử và so với Sigma

Bảng 3.7 là kết quả chính, đo một lần với cấu hình đã khóa. Dòng cuối là Sigma tính trên đúng 8 kỹ thuật của đề tài (mục 2.5.4), và là dòng dùng để so sánh.

*Bảng 3.7. Kết quả trên bộ thử*

| Cách | Bắt đúng | Sai mã | Báo nhầm | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Cấu hình A (không SLM) | 7/29 | 0 | 18 (0,55%) | 0,280 | 0,241 | 0,259 |
| Cấu hình B (bản gốc) | 7/29 | 0 | 16 (0,49%) | 0,304 | 0,241 | 0,269 |
| Cấu hình C (fine-tune) | 6/29 | 0 | 5 (0,15%) | 0,545 | 0,207 | 0,300 |
| Sigma, mọi kỹ thuật | 15/29 | 1 | 149 (4,53%) | 0,091 | 0,517 | 0,155 |
| **Sigma, đúng 8 kỹ thuật** | **15/29** | **0** | **77 (2,34%)** | **0,163** | **0,517** | **0,248** |

Chỉ có 29 phiên tấn công nên recall còn rất bất định: khoảng tin cậy 95% của cấu hình A là 12,2% đến 42,1%, của Sigma trên 8 kỹ thuật là 34,4% đến 68,6%. Khoảng thật còn rộng hơn vì các phiên trong cùng một file không độc lập. Tỷ lệ báo nhầm chắc hơn: A từ 0,35% đến 0,86%, Sigma từ 1,88% đến 2,92%.

**So với Sigma, chưa thể nói bên nào có F1 cao hơn.** Khi tính Sigma trên mọi kỹ thuật, F1 của Sigma chỉ là 0,155 và agent có vẻ hơn hẳn. Khi tính đúng 8 kỹ thuật, F1 của Sigma là 0,248, gần bằng cấu hình A. Chênh lệch F1 giữa A và Sigma có khoảng 95% từ -0,135 đến 0,153, giữa C và Sigma từ -0,137 đến 0,237; cả hai đều chứa số 0. Hai điều chắc chắn hơn: Sigma bắt nhiều phiên tấn công hơn A (8 phiên chỉ Sigma bắt được, không phiên nào chỉ A bắt được; McNemar p = 0,008), còn A báo nhầm ít hơn (p < 0,001).

**SLM không giúp bắt thêm phiên nào.** B cho kết quả giống hệt A ở mọi phiên tấn công. C mất một phiên (babyshark) vì chọn T1053.005, mã có điểm cao nhất nhưng thiếu dấu vết. B bớt 2 báo nhầm so với A (p = 0,5, chưa có ý nghĩa thống kê). C bớt 13 báo nhầm (p < 0,001), nhưng cả 13 phiên đều do SLM chọn mã thiếu dấu vết rồi bị Python từ chối tới hết lượt; không lần nào SLM trả lời là bình thường. Mức giảm là thật nhưng cơ chế là một lỗi được chặn lại, không phải khả năng nhận ra hoạt động bình thường.

**Kết quả phụ thuộc vào một nhãn đã đổi.** Bảng 3.8 tính lại với nhãn cũ T1059.001 của phiên babyshark (mục 2.6.2). A và B mất một phiên đúng và có thêm một kết luận sai mã. C không đổi vì không kết luận phiên này.

*Bảng 3.8. F1 theo hai cách gán nhãn phiên babyshark*

| Cách | Nhãn đang dùng (T1003.001) | Nhãn cũ (T1059.001) |
|---|---|---|
| Cấu hình A | 7/29, sai mã 0, F1 0,259 | 6/29, sai mã 1, F1 0,222 |
| Cấu hình B | 7/29, sai mã 0, F1 0,269 | 6/29, sai mã 1, F1 0,231 |
| Cấu hình C | 6/29, sai mã 0, F1 0,300 | 6/29, sai mã 0, F1 0,300 |
| Sigma, đúng 8 kỹ thuật | 15/29, sai mã 0, F1 0,248 | 14/29, sai mã 1, F1 0,231 |

Với cấu hình khóa và nhãn đang dùng, agent không kết luận sai mã lần nào trên bộ thử. Điều này không đúng với mọi cấu hình: khi hạ ngưỡng xuống 0,3 trên bộ phát triển, có một phiên bị kết luận sai mã.

**Báo nhầm khác nhau nhiều giữa các máy.** Bảng 3.9 cho thấy số gộp 0,55% che mất điều này. Máy Khôi có tỷ lệ báo nhầm 1,93%, gấp hơn 10 lần máy Thiên. Máy Thiên là máy đã cho log để học lớp bình thường, nên số của máy Khôi và máy lạ phản ánh đúng hơn việc dùng trên máy mới.

*Bảng 3.9. Số phiên báo nhầm theo máy*

| Máy | Số phiên | A | B | C | Sigma, 8 kỹ thuật |
|---|---|---|---|---|---|
| Máy Thiên, đợt 2 | 807 | 0 | 0 | 0 | 8 (0,99%) |
| Máy Thiên, đợt 3 | 1.704 | 3 (0,18%) | 3 (0,18%) | 2 (0,12%) | 17 (1,00%) |
| Máy Khôi | 779 | 15 (1,93%) | 13 (1,67%) | 3 (0,39%) | 52 (6,68%) |
| Máy lạ thứ hai | 1.332 | 5 (0,38%) | 3 (0,23%) | 2 (0,15%) | 16 (1,20%) |

### 3.4.5. Vì sao bỏ sót và báo nhầm

**Bỏ sót.** Trong 22 phiên bị A bỏ sót, 17 phiên dừng ở bước 2 vì điểm dưới 0,5 và 5 phiên dừng ở bước 3. Để biết bỏ ngưỡng thì được gì, nhóm kiểm dấu vết của cả 8 kỹ thuật trên mọi phiên rồi thử nhiều mức ngưỡng (Bảng 3.10). Phân tích này làm sau khi đã biết kết quả bộ thử, chỉ để tìm nguyên nhân, không dùng để chọn ngưỡng mới.

*Bảng 3.10. Ảnh hưởng của ngưỡng bước 2 khi không dùng SLM*

| Ngưỡng | 0,5 | 0,4 | 0,3 | 0,2 | 0,1 | Bỏ ngưỡng |
|---|---|---|---|---|---|---|
| Bắt đúng, trên 29 | 7 | 7 | 7 | 7 | 8 | 11 |
| Báo nhầm, trên 3.290 | 18 | 20 | 23 | 41 | 52 | 52 |

Bỏ hẳn ngưỡng cũng chỉ bắt được 11 phiên, vì 18 phiên còn lại không có dòng log nào khớp dấu vết của đúng kỹ thuật. Trong đó có 7 phiên T1136.001 chỉ ghi khóa SAM, 4 phiên T1105 đưa file vào máy bằng cách khác với các lệnh trong bộ dấu vết. Vậy bộ thử có hai điểm nghẽn: ngưỡng ở bước 2 làm mất 4 phiên, còn bộ dấu vết quá hẹp làm mất 18 phiên. Muốn bắt thêm thì phải mở rộng dấu vết trước.

**Báo nhầm.** Trên 4.622 phiên bình thường của bộ thử và máy lạ, mọi báo nhầm rơi vào ba kỹ thuật T1053.005, T1059.001 và T1547.001 (Bảng A.2). Phần mềm hợp lệ tạo tác vụ hẹn giờ, chạy PowerShell và ghi khóa Run giống hệt kẻ tấn công. Cả 5 báo nhầm trên máy lạ là T1059.001, chỉ vì dòng lệnh có `-NoProfile` hoặc `-nop` trong khi lệnh thật hỏi dung lượng RAM hoặc bản quyền Windows. Dấu vết đọc bộ nhớ LSASS không gây báo nhầm nào.

**Thời gian.** A mất trung bình 0,35 giây mỗi phiên. Phiên phải hỏi SLM mất từ 2 đến 2,7 phút trên CPU.

### 3.4.6. Theo dõi trực tiếp

Agent chạy liên tục 21,1 giờ trên máy Khôi ở chế độ không SLM, đọc 16.581 sự kiện Sysmon và theo dõi 502 phiên. Agent đưa ra đúng một kết luận, là lần nhóm cố ý ghi file vào thư mục Startup, báo sau 7,8 giây. Trên 501 phiên còn lại không có kết luận sai; theo quy tắc ba, cận trên 95% của tỷ lệ báo nhầm là khoảng 0,6%. Lần chạy này có bật thêm luật phụ cho thư mục Startup, khác cấu hình khóa. Chi tiết ở Phụ lục A.

## 3.5. Tổng hợp kết quả

Agent chạy trọn quy trình 6 bước trên laptop không có GPU và giải thích được từng kết luận bằng dòng log. Trên bộ thử, khả năng phát hiện thực tế mới có ở T1003.001 (5/6 phiên) và một phần T1053.005 (2/4 phiên); năm kỹ thuật còn lại có trong bộ thử không bắt được phiên nào và T1070.001 không có phiên nào để thử. So với Sigma cùng phạm vi, agent báo nhầm ít hơn nhưng bỏ sót nhiều hơn. SLM không bắt thêm được phiên nào; phần giảm báo nhầm đến từ bước kiểm chứng của Python.
