# Tuần 8 — D2: phi4-mini trước / sau fine-tune trên bộ phát triển

Đo ngày 3/12/2026 trên laptop Khôi (CPU, Ollama), commit `ba9f118`, cùng bộ với K2 và Sigma:
`data/bo-phat-trien-so-sanh-v1-v2.csv` (21 phiên tấn công, log Dũng 2.573 phiên, log Thiên tuần 1 526 phiên),
ngưỡng 0,5, luật Startup tắt.

## Mô hình

| | phi4-mini gốc | phi4-mini fine-tune (D1) |
|---|---|---|
| Tên trong Ollama | `phi4-mini:latest` | `phi4mini-tuan8:latest` |
| Nguồn | Ollama | LoRA D1 (60 mẫu, 3 epoch) gộp vào Phi-4-mini-instruct, chuyển GGUF |
| Lượng tử | Q4_K_M | Q4_K_M (`general.file_type = 15`, kiến trúc phi3, 32 lớp) |
| Mẫu chat | của Ollama | chép nguyên `TEMPLATE` của bản gốc (`ollama show phi4-mini --modelfile`) |

Fine-tune theo cách hỏi một lần (`SLM_PROMPT_MOI=1`, prompt kết luận của `slm.py`; `slm.py` không đổi từ 28/11).

## Kết quả

| Cách | Đúng | Sai mã | Báo nhầm | Precision | Recall | F1 | Giây TB phiên hỏi SLM |
|---|---|---|---|---|---|---|---|
| Hỏi một lần, phi4-mini gốc | 1/21 | 0 | 0,10% (3/3.099) | 0,250 | 0,048 | 0,080 | 98,4 |
| **Hỏi một lần, fine-tune** | **12/21** | 0 | 0,29% (9/3.099) | 0,571 | 0,571 | 0,571 | 94,2 |
| Vòng lặp, phi4-mini gốc (K2 lần 2) | 11/21 | 0 | 0,29% (9/3.099) | 0,550 | 0,524 | 0,537 | 133,5 (5,0 lượt) |
| **Vòng lặp, fine-tune** | **12/21** | 0 | 0,26% (8/3.099) | 0,600 | 0,571 | 0,585 | 101,8 (5,5 lượt) |
| Không SLM (luật + dấu vết, K2) | 12/21 | 0 | 0,32% (10/3.099) | 0,545 | 0,571 | 0,558 | - |
| Sigma (Hayabusa, T2) | 15/21 | 2 | 5,00% (155/3.099) | 0,087 | 0,714 | 0,155 | - |

Precision, Recall, F1 tính trên mọi file (gồm log bình thường đã dùng để chỉnh, nghiêng có lợi cho agent). SLM lỗi: 0
ở cả ba lần đo. Lệnh đo và bảng đầy đủ: `output/d2-goc`, `output/d2-ft`, `output/d2-ft-dieu-tra` (`bang.md`,
`ket_qua_phien.csv`).

## So từng phiên

- **phi4-mini gốc hỏi một lần gần như không bao giờ kết luận:** 11/12 phiên tấn công có hỏi SLM bị trả
  CHUA_XAC_NHAN. Chỉ T1547.001-1 được kết luận.
- **Bản fine-tune trùng với "không SLM" ở 3.151/3.152 phiên** (hỏi một lần) và 3.150/3.152 phiên (vòng lặp). Mọi phiên
  tấn công nó bắt được đều là phiên luật + dấu vết đã bắt. Khác biệt duy nhất nằm ở log bình thường:
  - Dũng #1656 (luật báo nhầm T1547.001): bản fine-tune chọn T1059.001, không qua kiểm chứng nên CHƯA XÁC NHẬN.
  - Dũng #2440 (luật báo nhầm T1547.001): vòng lặp fine-tune hết lượt, CHƯA XÁC NHẬN.
- Trên 10 lần hỏi SLM ở log bình thường, bản fine-tune hỏi một lần chọn một mã kỹ thuật ở cả 10 lần, không lần nào
  chọn BINH_THUONG; báo nhầm giảm (10 → 9 → 8) là do bước kiểm chứng và giới hạn lượt chặn lại, không phải do SLM
  nhận ra hoạt động bình thường.

## Đọc kết quả

1. **Fine-tune có tác dụng rõ ở định dạng và tính quyết đoán:** cùng cách hỏi, recall từ 0,048 lên 0,571.
2. **Nhưng mô hình fine-tune học đúng quy tắc của luật: chọn ứng viên đủ dấu vết.** Dữ liệu huấn luyện chỉ có mẫu tấn
   công, đáp án luôn là ứng viên đủ dấu vết khớp chuỗi tấn công đã biết, không có mẫu BINH_THUONG, nên kết quả này là
   đúng như dữ liệu dạy. Mô hình không học được cách phân biệt tấn công với hoạt động bình thường.
3. **Trả lời câu hỏi cốt lõi trên bộ phát triển:** SLM, gốc hay fine-tune, chưa phát hiện tốt hơn luật + dấu vết.
   Vòng lặp với bản fine-tune cho F1 cao nhất trong các cách của agent (0,585 so với 0,558), nhưng chênh lệch chỉ là 2
   phiên trên 3.099 phiên bình thường, chưa đủ để nói là tốt hơn.
4. Agent (mọi cấu hình) có precision cao hơn Sigma khoảng 6-7 lần, đổi lại recall thấp hơn (Sigma 15/21, agent 12/21).
5. Muốn SLM thật sự phân biệt được hoạt động bình thường thì cần mẫu BINH_THUONG đúng (phiên bình thường đủ dấu vết từ
   máy thật), mà log của nhóm gần như không có (log Dũng bản 353 phiên: 1 phiên).

## Hạn chế

- Bộ phát triển nhỏ (21 phiên tấn công, 5 kỹ thuật); log bình thường đã dùng để chỉnh agent.
- Mẫu chat của Ollama cho phi4-mini không thêm `<|end|>` sau lời nhắc hệ thống, khác mẫu chat Hugging Face dùng lúc
  huấn luyện. Cả hai mô hình được đo với cùng mẫu của Ollama nên so sánh vẫn cùng điều kiện.
- Bản fine-tune dùng adapter epoch 3 (loss huấn luyện 0,009, gần như thuộc lòng 60 mẫu); không có tập kiểm tra riêng.
