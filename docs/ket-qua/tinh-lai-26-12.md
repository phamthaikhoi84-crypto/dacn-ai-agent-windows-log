# Tính lại ngày 26/12/2026 theo góp ý của thầy

Không chạy lại agent, không đổi cấu hình khóa. Số liệu gốc ở `tinh-lai-26-12.json`.

## 1. Sigma chỉ tính 8 kỹ thuật

Chạy lại Hayabusa 4.5.0 với bộ luật `hayabusa-rules` ngày 1/12/2026 (commit `c09d0a4`, 5.021 luật, mức medium trở lên). Tính trên mọi kỹ thuật ra đúng số
đã báo cáo (15/29, 149 báo nhầm, F1 0,155), rồi mới lọc cảnh báo mang một trong 8 mã của đề tài.

| Cách | Bắt đúng | Sai mã | Báo nhầm | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Không SLM | 7/29 | 0 | 18 (0,55%) | 0,280 | 0,241 | 0,259 |
| Vòng lặp, phi4-mini gốc | 7/29 | 0 | 16 (0,49%) | 0,304 | 0,241 | 0,269 |
| Vòng lặp, fine-tune | 6/29 | 0 | 5 (0,15%) | 0,545 | 0,207 | 0,300 |
| Sigma, mọi kỹ thuật | 15/29 | 1 | 149 (4,53%) | 0,091 | 0,517 | 0,155 |
| Sigma, đúng 8 kỹ thuật | 15/29 | 0 | 77 (2,34%) | 0,163 | 0,517 | 0,248 |

Hiệu F1 (không SLM trừ Sigma 8 kỹ thuật): khoảng 95% từ -0,135 đến 0,153, chứa số 0. McNemar: Sigma bắt nhiều hơn (8 so với 0 phiên, p = 0,008), agent báo nhầm
ít hơn (1 so với 60 phiên, p < 0,001). Trên máy lạ thứ hai, Sigma 8 kỹ thuật báo nhầm 16/1.332, agent 5 / 3 / 2.

## 2. Nhãn cũ của babyshark (T1059.001)

Không SLM 6/29, sai mã 1, F1 0,222. Vòng lặp gốc 6/29, sai mã 1, F1 0,231. Fine-tune không đổi (0,300). Sigma 8 kỹ thuật 14/29, sai mã 1, F1 0,231.

## 3. Trần của bộ dấu vết

Chỉ 11/29 phiên tấn công có dòng log khớp dấu vết của đúng kỹ thuật. Bỏ hẳn ngưỡng bước 2: 11/29, báo nhầm 52. Ngưỡng 0,3: 7/29, báo nhầm 23.

## 4. SLM gọi công cụ đúng hay sai (25 phiên có hỏi SLM)

| Loại lượt | Bản gốc | Fine-tune |
|---|---|---|
| Gọi đúng | 46 | 51 |
| Gọi lặp, bị khóa | 22 | 49 |
| Tham số không đọc được | 7 | 0 |
| Kết luận bị từ chối | 13 | 33 |
| Kết luận được nhận | 23 | 11 |

## Chạy lại (PowerShell thường, đứng ở thư mục gốc repo)

```powershell
python src\doi_chieu_cong_bang.py --sigma output\bang_phien_bo_thu\so_sanh_sigma.csv
python src\kiem_tran_dau_vet.py --thu-muc D:\DoAnChuyenNganh\log D:\DoAnChuyenNganh\log-binh-thuong --cache output\do-cuoi-goc
```
