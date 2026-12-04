# Tuần 8 — Đo cuối trên bộ thử (đo một lần)

Đo ngày 3/12/2026 trên laptop Khôi (CPU, Ollama), commit `322a3ef` (tag `khoa-do-cuoi-tuan8`). Bộ thử
`data/bo-thu.csv`: 25 file đo được, 1 dòng chưa tính (`sysmon_10_1_memdump_comsvcs_minidump.evtx`, còn ghi "can kiem
tra"). **Cấu hình khóa đo bộ thử đúng một lần.** Sau khi xem kết quả, nhóm không đổi cấu hình, không chạy lại. Bộ thử
đã được đo ở tuần 5–6 với cấu hình cũ (xem Hạn chế).

Cấu hình khóa: mẫu chuỗi `mau_chuoi.json` (sha256 `4255be121581`), ngưỡng 0,5, 3 ứng viên, dấu vết bắt buộc sau K5,
vòng lặp điều tra tối đa 6 lượt, luật Startup tắt. SLM lỗi: 0 ở cả ba chế độ.

```powershell
$env:SLM_MODEL = "phi4-mini:latest"
python src\danh_gia.py --thu-muc D:\DoAnChuyenNganh\log D:\DoAnChuyenNganh\log-phat-trien\benign-dung-thien1 D:\DoAnChuyenNganh\log-binh-thuong --che-do khong-slm dieu-tra --ra output\do-cuoi-goc
$env:SLM_MODEL = "phi4mini-tuan8:latest"
python src\danh_gia.py --thu-muc (như trên) --che-do dieu-tra --khong-do-som --ra output\do-cuoi-ft
```

## Bảng chính

Chỉ tính file chưa dùng để chỉnh agent: **29 phiên tấn công** (19 file evtx-samples) và **3.290 phiên bình thường**
(Thiên tuần 3: 807, Thiên tuần 4: 1.704, máy Khôi 7 ngày: 779).

| Chế độ | Đúng | Sai mã | Bỏ sót: dừng bước 2 / chưa xác nhận | Báo nhầm | Precision | Recall | F1 | Giây TB/phiên | Phiên hỏi SLM: số, giây TB, lượt TB |
|---|---|---|---|---|---|---|---|---|---|
| Không SLM (luật + dấu vết) | 7/29 | 0 | 17 / 5 | 0,55% (18/3.290) | 0,280 | 0,241 | 0,259 | 0,35 | - |
| Vòng lặp, phi4-mini gốc | 7/29 | 0 | 17 / 5 | 0,49% (16/3.290) | 0,304 | 0,241 | 0,269 | 1,27 | 25; 161,6; 4,4 |
| Vòng lặp, fine-tune (D1) | 6/29 | 0 | 17 / 6 | 0,15% (5/3.290) | 0,545 | 0,207 | 0,300 | 1,13 | 25; 130,8; 5,8 |
| Sigma (Hayabusa, Thiên) | 15/29 | 1 | 13 không cảnh báo | 4,53% (149/3.290) | 0,091 | 0,517 | 0,155 | - | - |

Khoảng tin cậy 95% (Wilson), để thấy mẫu nhỏ đến mức nào: recall 7/29 là 12–42%, 6/29 là 10–38%; báo nhầm 18/3.290
là 0,35–0,86%, 5/3.290 là 0,06–0,36%.

Tính cả file đã dùng để chỉnh (log Dũng, 3 phiên tấn công): Không SLM F1 0,239 (8/32, báo nhầm 27/5.863); vòng lặp gốc
0,250 (8/32, 24/5.863); vòng lặp fine-tune 0,275 (7/32, 12/5.863).

### So với Sigma (mọi file)

Sigma do Thiên đo trên mọi file của bộ thử (`tuan8-do-cuoi-sigma.md`): 32 phiên tấn công, 5.863 phiên bình thường,
cùng cách tính với dòng "mọi file" của agent (FP = báo nhầm trên log bình thường + kết luận sai mã). Sigma không được
chỉnh theo file nào nên phạm vi mọi file công bằng với Sigma; agent ở phạm vi này hơi được lợi ở log Dũng.

| Cách | Đúng | Sai mã | Báo nhầm | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Sigma (Hayabusa, Thiên) | 16/32 | 2 | 4,71% (276/5.863) | 0,054 | 0,500 | 0,098 |
| Không SLM | 8/32 | 0 | 0,46% (27/5.863) | 0,229 | 0,250 | 0,239 |
| Vòng lặp, phi4-mini gốc | 8/32 | 0 | 0,41% (24/5.863) | 0,250 | 0,250 | 0,250 |
| Vòng lặp, fine-tune | 7/32 | 0 | 0,20% (12/5.863) | 0,368 | 0,219 | 0,275 |

| Kỹ thuật | Phiên | Sigma | Không SLM |
|---|---|---|---|
| T1003.001 | 7 | 7 | 6 |
| T1053.005 | 4 | 2 | 2 |
| T1547.001 | 4 | 4 | 0 |
| T1105 | 4 | 2 | 0 |
| T1136.001 | 7 | 1 | 0 |
| T1021.001 | 5 | 0 (2 sai mã) | 0 |
| T1059.001 | 1 | 0 | 0 |

### Báo nhầm theo máy

| File | Số phiên | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune |
|---|---|---|---|---|
| benign_sysmon_thien_tuan3.evtx | 807 | 0 | 0 | 0 |
| benign_sysmon_thien_tuan4.evtx | 1.704 | 3 | 3 | 2 |
| may-khoi-7ngay.evtx | 779 | 15 | 13 | 3 |
| benign_sysmon_dung.evtx (đã dùng để chỉnh, không tính) | 2.573 | 9 | 8 | 7 |

### Phát hiện theo kỹ thuật

| Kỹ thuật | Phiên | Không SLM | Vòng lặp gốc | Vòng lặp fine-tune | Sigma | Bỏ sót ở đâu (agent) |
|---|---|---|---|---|---|---|
| T1003.001 | 6 | 5 | 5 | 4 | 6 | rdrleakdiag: thiếu dấu vết; babyshark: fine-tune hết lượt |
| T1053.005 | 4 | 2 | 2 | 2 | 2 | phiên thứ 2 của schedtask và mshta: thiếu dấu vết |
| T1059.001 | 1 | 0 | 0 | 0 | 0 | powercat: thiếu dấu vết |
| T1021.001 | 3 | 0 | 0 | 0 | 0 (1 sai mã) | dừng bước 2 (điểm 0) |
| T1105 | 4 | 0 | 0 | 0 | 2 | 3 dừng bước 2; smbmap: ứng viên T1053.005 thiếu dấu vết |
| T1136.001 | 7 | 0 | 0 | 0 | 1 | dừng bước 2 (điểm 0,015) |
| T1547.001 | 4 | 0 | 0 | 0 | 4 | dừng bước 2 (điểm 0,015–0,165) |

## So từng phiên

**Vòng lặp gốc so với không SLM:** mọi phiên tấn công giống hệt. Ở log bình thường chưa chỉnh, khác 3 phiên: máy Khôi
#66 và #82 hết lượt (SLM kết luận T1070.001, ứng viên không có dấu vết, bị kiểm chứng từ chối), Thiên tuần 4 #1466 đổi
mã (T1547.001 → T1059.001) nhưng vẫn báo nhầm. Báo nhầm giảm 18 → 16 là do hết lượt, không phải SLM nhận ra bình thường.

**Vòng lặp fine-tune so với không SLM:** khác 14 phiên (13 phiên bình thường, 1 phiên tấn công). Cả 14 đều theo một
kiểu: SLM kết luận một ứng viên **không có dấu vết bắt buộc**, bước kiểm chứng từ chối, 2 lượt cuối lặp lại đúng kết
luận đó, hết 6 lượt, phiên thành CHƯA XÁC NHẬN.

| SLM chọn | Trong khi ứng viên đủ dấu vết là | Phiên | Loại |
|---|---|---|---|
| T1070.001 (ứng viên thứ 2) | T1053.005 | máy Khôi #46, 64, 72, 75, 76, 80, 82, 84 | bình thường (8) |
| T1003.001 | T1547.001 hoặc T1059.001 | máy Khôi #277, 465, 521, 701; Thiên tuần 4 #1466 | bình thường (5) |
| T1053.005 (điểm cao nhất) | T1003.001 | babyshark_mimikatz_powershell #4 | **tấn công**: mất 1 phát hiện đúng |

Không phiên nào SLM fine-tune trả BINH_THUONG. Trên bộ phát triển, bản fine-tune trùng với "không SLM" ở 3.150/3.152
phiên vì nó chọn đúng ứng viên đủ dấu vết; trên máy Khôi (máy mới) nó chọn sai ứng viên ở 12/15 phiên. Độ dài prompt
không giải thích được: phiên log Dũng cũng dài 2.700–5.000 token mà nó vẫn chọn đúng. Nguyên nhân để D3 (Dũng) xem.

## Đọc kết quả

1. **Recall giảm mạnh từ bộ phát triển (12/21, 57%) sang bộ thử (7/29, 24%).** Trong 22 phiên bỏ sót, 17 phiên dừng
   ở bước 2 (không ứng viên nào đạt ngưỡng 0,5): toàn bộ T1021.001, T1136.001, T1547.001 và 3/4 phiên T1105. 5 phiên
   còn lại có ứng viên nhưng thiếu dấu vết. SLM chỉ được gọi sau bước 3 nên không cứu được phiên nào trong số này:
   **điểm nghẽn là mẫu chuỗi và dấu vết, không phải SLM.** Mẫu chuỗi học từ ít dữ liệu (T1136.001 chỉ 3 chuỗi từ 1
   file), nên biến thể mới trong evtx-samples không khớp.
2. **phi4-mini gốc không thay đổi phát hiện.** 7/29 như không SLM; báo nhầm giảm 2 phiên nhờ giới hạn lượt.
3. **Bản fine-tune có F1 cao nhất (0,300) và báo nhầm thấp nhất (5), nhưng không được đọc là "fine-tune giảm 72% báo
   nhầm".** 13 phiên bớt báo nhầm và 1 phiên tấn công bị mất đều do cùng một lỗi: SLM chọn ứng viên thiếu dấu vết, kiểm
   chứng chặn lại. Đây không phải khả năng nhận ra hoạt động bình thường. Với 7 phiên tấn công có hỏi SLM (đều là phiên
   ngắn 1–10 dòng từ evtx-samples) và 18 phiên bình thường dài, không tách được đây là tín hiệu thật hay do khác độ dài
   và nguồn phiên.
4. **Bước kiểm chứng làm đúng việc của nó:** ở cả ba chế độ, KẾT LUẬN sai mã = 0. Khi SLM sai, hệ thống không kết luận
   thay vì báo sai kỹ thuật.
5. **Trả lời câu hỏi cốt lõi trên bộ thử:** SLM (gốc hay fine-tune) không phát hiện tốt hơn luật + dấu vết. Chênh lệch
   báo nhầm đến từ kiểm chứng và giới hạn lượt. Kết luận này giống bộ phát triển (`tuan8-d2-fine-tune.md`).
6. **Chi phí:** không SLM 0,35 giây/phiên; có vòng lặp 1,1–1,3 giây/phiên trung bình, nhưng mỗi phiên phải hỏi SLM mất
   2–2,7 phút trên CPU (máy Khôi: 15 phiên hỏi SLM chiếm gần hết 2.891 giây).
7. **So với Sigma:** trên phạm vi bảng chính, Sigma bắt 15/29 so với 7/29 của agent nhưng báo nhầm 149 phiên so với
   18 / 16 / 5; F1 Sigma 0,155, agent 0,259–0,300. Phạm vi mọi file cũng vậy: Sigma bắt gấp đôi (16/32 so với 8/32),
   báo nhầm gấp khoảng 10 lần (276 so với 27); F1 của agent cao hơn 2,4–2,8 lần. Cùng xu hướng với bộ phát triển (Sigma 15/21, báo nhầm 5%).
   Phần Sigma hơn nằm ở T1547.001 (4 so với 0) và T1105 (2 so với 0): luật Sigma bắt từng sự kiện đơn lẻ (khóa Run,
   file trong thư mục Startup), còn agent chặn các phiên này ngay ở bước 2 vì mẫu chuỗi không khớp, chưa kịp tới bước
   kiểm dấu vết (agent có luật dấu vết cho T1547.001 từ K5, nhưng không được dùng tới). Đây là hạn chế của thiết kế "mẫu chuỗi trước, dấu vết sau".

## Hạn chế

- Bộ thử không phải "chưa thấy": tuần 5 và tuần 6 đã đo trên bộ thử với cấu hình cũ (`tuan5-lan4-hai-che-do.md`,
  `tuan6-lan6-*.md`, `tuan6-k3-slm-*.md`), nên nhóm đã biết các phiên bỏ sót và báo nhầm. Từ tuần 6 mọi chỉnh sửa làm
  trên bộ phát triển; luật Startup (thiết kế sau khi đọc bộ thử) để tắt. Phép đo trên dữ liệu chưa ai xem là máy lạ
  thứ hai (`tuan8-k6-may-la-thu-hai.md`).
- 29 phiên tấn công từ 19 file evtx-samples, mỗi file một kịch bản dựng sẵn, phiên ngắn; 3 máy bình thường. Khoảng tin
  cậy rộng, chênh 1–2 phiên không có ý nghĩa.
- Phiên tấn công ngắn, phiên bình thường dài: hành vi SLM khác nhau giữa hai loại bị lẫn với độ dài và nguồn phiên.
- `may-khoi-7ngay.evtx` đã được đo một lần trước khi sửa bước 4 (tuần 7), nhóm đã biết 15 kết luận nhầm của nó. File
  không dùng để chỉnh agent, nhưng không hoàn toàn "chưa thấy".
- 1 file tấn công (comsvcs) chưa gán nhãn xong nên chưa tính.

## Việc tiếp theo

- Dũng (D3): phân tích 14 phiên fine-tune chọn ứng viên thiếu dấu vết, đặc biệt 8 phiên T1070.001 trên máy Khôi.
- K6: đã đo log máy lạ thứ hai (máy chưa thấy) bằng đúng cấu hình khóa này, ghi riêng ở
  `tuan8-k6-may-la-thu-hai.md`: báo nhầm 5 / 3 / 2 trên 1.332 phiên (không SLM / vòng lặp gốc / fine-tune).

Bảng đầy đủ và từng phiên: `output/do-cuoi-goc`, `output/do-cuoi-ft` (`bang.md`, `ket_qua_phien.csv`, `dieu-tra/`).
