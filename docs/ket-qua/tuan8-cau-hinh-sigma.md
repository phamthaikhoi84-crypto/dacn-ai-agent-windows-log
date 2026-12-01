# Tuần 8 — Cấu hình Sigma (chốt trước khi chạy)

Chốt ngày 1/12/2026, trước khi chạy trên bộ phát triển. Không chỉnh theo kết quả.

## Công cụ

Hayabusa 4.5.0 (Windows x64), tải từ https://github.com/Yamato-Security/hayabusa/releases

Lý do chọn Hayabusa thay vì Chainsaw: cài đặt đơn giản (1 file exe), có lệnh `update-rules` tự đồng bộ bộ luật SigmaHQ + luật riêng của Hayabusa, hỗ trợ tốt log Windows/Sysmon, xuất CSV dễ ghép với bảng phiên của agent.

## Bộ luật

Toàn bộ thư mục `rules\` mặc định sau khi chạy `update-rules` ngày 1/12/2026 (gồm bộ luật SigmaHQ công khai + luật riêng của Hayabusa), tổng **5.021 file luật** (`.yml`). Không lọc hay bớt luật nào trước khi chạy. Vì log của nhóm chỉ có kênh Sysmon, các luật nhắm vào kênh khác (Security, Application...) sẽ không có sự kiện nào khớp, không ảnh hưởng kết quả.

## Mức cảnh báo

**Medium trở lên** (medium, high, critical) được tính là "có cảnh báo". Bỏ qua low và informational.

Lý do: gần với tinh thần ngưỡng 0,5 của agent (chỉ báo khi khá chắc chắn), để so sánh công bằng hơn là so với mức báo động thấp nhất của Sigma (dễ gây báo nhầm rất cao, không phản ánh đúng năng lực thực tế của luật Sigma khi dùng cho giám sát).

## Cam kết

Cấu hình này không thay đổi sau khi xem kết quả chạy trên bộ phát triển hay log bình thường. Nếu sau này cần đổi mức cảnh báo hoặc bộ luật, sẽ ghi lại lý do và thời điểm đổi riêng, không sửa file này.