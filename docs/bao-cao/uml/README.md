# Hồ sơ thiết kế UML (tuần 9, K2)

Bốn sơ đồ cho mục "Thiết kế hệ thống" của chương 3. Mỗi sơ đồ có:
- mã nguồn Mermaid (`*.mmd`): sửa bằng chữ, GitHub tự vẽ khi mở file này;
- ảnh PNG (`*.png`, độ phân giải gấp đôi) để chèn vào báo cáo Word.

Các sơ đồ vẽ theo code ở commit `f24f876` (cấu hình khóa `khoa-do-cuoi-tuan8`, cộng báo cáo tự động K1 tuần 9).
Giao diện Streamlit (`giao_dien.py`) là việc D1 của Dũng ở tuần 9, đang làm.

Xuất lại ảnh sau khi sửa `.mmd`: dán mã vào https://mermaid.live rồi tải PNG, hoặc dùng tiện ích Mermaid của VS Code.

## Hình 3.1. Sơ đồ ca sử dụng

![Sơ đồ ca sử dụng](01-ca-su-dung.png)

Hai tác nhân: chuyên viên phân tích SOC (người dùng agent) và nhóm phát triển (huấn luyện, fine-tune, đo đánh giá).
Ba cách chạy agent (quét file `.evtx`, phát lại theo thời gian, theo dõi trực tiếp) và việc đo đánh giá đều gồm
(«include») ca "Phát hiện kỹ thuật tấn công", tức quy trình 6 bước. "Điều tra bằng SLM" mở rộng («extend») ca
phát hiện vì chỉ chạy khi bật chế độ vòng lặp điều tra; khi chạy không SLM, agent dừng ở luật và dấu vết. "Nối chuỗi
tấn công" chỉ có ở chế độ theo dõi trực tiếp. Hai hệ thống ngoài là Windows (Sysmon, PowerShell 4104 làm nguồn log)
và Ollama (chạy SLM cục bộ).

```mermaid
flowchart LR
  CV["«tác nhân»<br/>Chuyên viên<br/>phân tích SOC"]
  NP["«tác nhân»<br/>Nhóm phát triển"]

  subgraph HT["Hệ thống: AI Agent phát hiện mối đe dọa dựa trên log Windows"]
    direction LR
    subgraph G1[" "]
      direction TB
      UC1(["Quét file log .evtx"])
      UC3(["Phát lại log theo thời gian"])
      UC2(["Theo dõi trực tiếp<br/>máy đang chạy"])
      UC7(["Xem báo cáo kèm bằng chứng<br/>(giao diện Streamlit: phiên, lượt, cảnh báo)"])
      UC11(["Đo đánh giá trên bộ thử,<br/>so sánh với Sigma"])
      UC9(["Huấn luyện mẫu chuỗi hành vi"])
      UC10(["Fine-tune SLM (QLoRA)"])
    end
    subgraph G2[" "]
      direction TB
      UC4(["Phát hiện kỹ thuật tấn công<br/>(quy trình 6 bước)"])
      UC8(["Nối chuỗi tấn công theo máy"])
      UC5(["Điều tra bằng SLM<br/>(vòng lặp, tối đa 6 lượt)"])
    end
  end

  WIN["«hệ thống ngoài»<br/>Windows + Sysmon,<br/>PowerShell 4104"]
  OLL["«hệ thống ngoài»<br/>Ollama<br/>(SLM chạy cục bộ)"]

  CV --- UC1
  CV --- UC3
  CV --- UC2
  CV --- UC7
  NP --- UC11
  NP --- UC9
  NP --- UC10

  UC1 -. "«include»" .-> UC4
  UC3 -. "«include»" .-> UC4
  UC2 -. "«include»" .-> UC4
  UC11 -. "«include»" .-> UC4
  UC7 -. "«include»" .-> UC1
  UC8 -. "«extend»" .-> UC2
  UC5 -. "«extend»" .-> UC4

  UC2 --- WIN
  UC5 --- OLL
  style G1 fill:none,stroke:none
  style G2 fill:none,stroke:none
```

## Hình 3.2. Sơ đồ hoạt động: quy trình 6 bước trên một phiên

![Sơ đồ hoạt động](02-hoat-dong-6-buoc.png)

Mỗi phiên đi qua các bước [1]–[6] và kết thúc ở một trong bốn kết quả: BÌNH THƯỜNG (dừng ở bước 2, điểm dưới 0,5),
CHƯA XÁC NHẬN (thiếu dấu vết, hết lượt, hoặc SLM vẫn cho là bình thường sau khi bị hỏi lại), SLM LỖI, hoặc KẾT LUẬN.
Chỉ có một đường đi tới KẾT LUẬN: qua bước [5] kiểm chứng, do Python làm, kể cả ở chế độ không SLM. Kết luận bị từ
chối thì lý do được trả lại cho SLM để điều tra tiếp trong số lượt còn lại. Bước [6] chỉ chạy sau khi đã kết luận
nên không đổi kết luận. Chi tiết từng lượt của bước [4] ở Hình 3.3.

```mermaid
flowchart TD
  S((Bắt đầu)) --> A["Đọc log: file .evtx hoặc kênh Sysmon, PowerShell đang chạy<br/>rồi nạp vào bảng su_kien trong DuckDB"]
  A --> C["[1] Gom phiên: cùng máy + LogonId + cây tiến trình,<br/>hai sự kiện liền nhau cách nhau không quá 300 giây"]
  C --> D{"Còn phiên<br/>chưa xét?"}
  D -- có --> F["[2] Đổi sự kiện thành ký hiệu hành vi,<br/>chấm điểm với mẫu chuỗi, lấy tối đa 3 ứng viên"]
  F --> G{"Điểm cao nhất<br/>≥ 0,5?"}
  G -- không --> R1["BÌNH THƯỜNG"]
  G -- có --> H["[3] Tìm dấu vết bắt buộc của các ứng viên<br/>đạt ngưỡng (truy vấn DuckDB)"]
  H --> I{"Có ứng viên<br/>đủ dấu vết?"}
  I -- không --> R2["CHƯA XÁC NHẬN<br/>(chờ thêm sự kiện)"]
  I -- có --> J{"Chế độ?"}
  J -- "không SLM" --> K["Chọn ứng viên điểm cao nhất<br/>có đủ dấu vết"]
  K --> V
  J -- "vòng lặp điều tra" --> L["[4] Vòng lặp điều tra: mỗi lượt SLM chọn 1 công cụ<br/>(JSON), Python chạy và trả kết quả; tối đa 6 lượt"]
  L -- "SLM gọi ket_luan<br/>với mã kỹ thuật" --> V["[5] Kiểm chứng: mã nằm trong ứng viên,<br/>đủ dấu vết, dòng bằng chứng là dòng dấu vết"]
  V -- "không đạt: trả lý do,<br/>còn lượt" --> L
  L -- "hết lượt / SLM vẫn cho là<br/>bình thường / Ollama lỗi" --> R4["CHƯA XÁC NHẬN<br/>hoặc SLM LỖI"]
  V -- đạt --> R3["KẾT LUẬN tấn công"]
  R3 --> P{"Bật<br/>--canh-bao?"}
  P -- có --> Q["[6] SLM viết giải thích, đề xuất ứng phó<br/>từ dòng bằng chứng (không đổi kết luận)"]
  R1 --> W["Ghi kết quả phiên<br/>(và vào bao_cao.json nếu bật --bao-cao)"]
  R2 --> W
  R4 --> W
  P -- không --> W
  Q --> W
  W --> D
  D -- không --> Z["Tổng kết, xuất báo cáo"] --> E((Kết thúc))

  classDef kq fill:#eef3fb,stroke:#3b5b92
  classDef tc fill:#fbeeee,stroke:#a33
  class R1,R2,R4 kq
  class R3 tc
```

## Hình 3.3. Sơ đồ tuần tự: vòng lặp điều tra (bước 4–5)

![Sơ đồ tuần tự](03-tuan-tu-dieu-tra.png)

Mỗi lượt, `dieu_tra.py` gửi toàn bộ hội thoại cho Ollama kèm khuôn JSON (tham số `format`). Khuôn này chỉ cho phép
các hành động còn dùng được: hành động bị gọi lặp thì bị khóa, hai lượt cuối chỉ còn `ket_luan`. SLM trả về
`giai_thich` (tối đa 300 ký tự) cùng một hành động. `tra_event_id`, `tra_mitre` đọc bảng có sẵn trong code;
`lay_log_quanh`, `kiem_dau_vet` truy vấn DuckDB. `ket_luan` chạy kiểm chứng bước 5: mã phải nằm trong ứng viên,
phiên phải đủ dấu vết, và dòng bằng chứng SLM nêu phải là dòng dấu vết. Không đạt thì SLM nhận lý do cùng các dòng
dấu vết đúng và thử lại ở lượt sau (ví dụ log Dumpert trong demo tuần 8: lượt 5 bị từ chối, lượt 6 kết luận đúng).

```mermaid
sequenceDiagram
  autonumber
  participant A as agent.py<br/>(xu_ly_phien)
  participant D as dieu_tra.py<br/>(vòng lặp điều tra)
  participant S as Ollama<br/>(phi4-mini, localhost:11434)
  participant C as CongCu<br/>(5 công cụ)
  participant DB as DuckDB<br/>(bảng su_kien)

  A->>D: dieu_tra(phiên, ứng viên, điểm, dấu vết bước 3)
  D->>D: chọn dòng log quanh dấu vết, đánh số L1, L2, ...
  loop Lượt 1 đến 6
    D->>S: POST /api/chat (tin nhắn + format = khuôn JSON)
    Note over D,S: enum chỉ gồm hành động còn được phép,<br/>2 lượt cuối chỉ còn ket_luan
    S-->>D: {"giai_thich", "hanh_dong", tham số}
    alt JSON không hợp lệ hoặc gọi lặp hành động cũ
      D->>D: báo lỗi định dạng / khóa hành động đó
    else tra_event_id hoặc tra_mitre
      D->>C: tra bảng có sẵn
      C-->>D: ý nghĩa Event ID / mô tả, dấu vết, hoạt động dễ nhầm
    else lay_log_quanh hoặc kiem_dau_vet
      D->>C: gọi công cụ
      C->>DB: SQL theo máy, LogonId, khoảng thời gian
      DB-->>C: các dòng log
      C-->>D: dòng mới (đánh số tiếp) / vị trí dòng dấu vết
    else ket_luan(ma, bang_chung)
      D->>C: kiểm chứng (bước 5)
      C->>DB: dòng bằng chứng có phải dấu vết của ma?
      DB-->>C: kết quả
      alt đạt
        C-->>D: chấp nhận
        D-->>A: KET_LUAN (mã, dòng bằng chứng, các lượt)
      else không đạt
        C-->>D: KẾT LUẬN BỊ TỪ CHỐI, lý do, dòng dấu vết đúng
      end
    end
    D->>D: thêm "KẾT QUẢ ..." vào tin nhắn cho lượt sau
  end
  D-->>A: HET_LUOT / SLM_BINH_THUONG / LOI_SLM
  A->>A: ghi kết quả phiên (bao_cao.py khi bật --bao-cao)
```

## Hình 3.4. Sơ đồ thành phần

![Sơ đồ thành phần](04-thanh-phan.png)

Lõi phát hiện là các module Python chạy trên CPU của laptop, do `agent.py` điều phối. Ba cửa vào (`dacn.py`,
`theo_doi.py`, `danh_gia.py`) đều gọi cùng `agent.py`, nên số đo của `danh_gia.py` là số đo của đúng code chạy thật.
Log được chuẩn hóa vào bảng `su_kien` của DuckDB; bước 1, 3, 4 truy vấn bảng này. Bước 2 đọc mẫu chuỗi đã học
(`models/mau_chuoi.json`). SLM gọi qua Ollama REST API trên máy (`localhost:11434`), log không ra khỏi máy.
Fine-tune (QLoRA trên Google Colab) và Hayabusa/Sigma nằm ngoài luồng phát hiện: một bên tạo mô hình
`phi4mini-tuan8` cho Ollama, một bên làm đường nền để so sánh.

```mermaid
flowchart LR
  subgraph NGUON["Nguồn log Windows"]
    direction TB
    EVTX[("File .evtx<br/>Sysmon, PowerShell 4104")]
    KENH[("Kênh nhật ký đang chạy<br/>(pywin32 hoặc wevtutil)")]
  end

  subgraph VAO["Cửa vào và đánh giá"]
    direction TB
    DACN["dacn.py<br/>dòng lệnh"]
    TD["theo_doi.py<br/>theo dõi trực tiếp<br/>+ chuoi_tan_cong.py"]
    DG["danh_gia.py<br/>đo P, R, F1, báo nhầm"]
    HY["Hayabusa + luật Sigma<br/>(doi_chieu_sigma.py)"]
  end

  subgraph LOI["Lõi phát hiện (Python, chạy CPU)"]
    direction TB
    AG["agent.py<br/>điều phối 6 bước"]
    DL["doc_log.py<br/>đọc, chuẩn hóa"]
    GP["gom_phien.py<br/>bước 1"]
    KH["ky_hieu.py, train.py<br/>bước 2"]
    DV["dau_vet.py<br/>bước 3"]
    DT["dieu_tra.py, slm.py<br/>bước 4-6"]
    BC["bao_cao.py"]
  end

  subgraph DULIEU["Dữ liệu"]
    direction TB
    DB[("DuckDB<br/>bảng su_kien")]
    MC[("mau_chuoi.json")]
    OUT[("bao_cao.json, .md")]
  end

  subgraph NGOAI["Dịch vụ, công cụ ngoài"]
    direction TB
    OL["Ollama REST API<br/>localhost:11434<br/>phi4-mini / phi4mini-tuan8"]
    GD["giao_dien.py<br/>Streamlit"]
    COLAB["Google Colab T4<br/>QLoRA → GGUF Q4_K_M"]
  end

  EVTX --> DACN
  KENH --> TD
  DACN --> AG
  TD --> AG
  DG --> AG
  AG --> DL
  AG --> GP
  AG --> KH
  AG --> DV
  AG --> DT
  AG --> BC
  DL --> DB
  GP --> DB
  DV --> DB
  DT --> DB
  KH --> MC
  BC --> OUT
  DT --> OL
  OUT --> GD
  HY -. "đối chiếu<br/>theo phiên" .-> DG
  COLAB -. "mô hình fine-tune" .-> OL
```
