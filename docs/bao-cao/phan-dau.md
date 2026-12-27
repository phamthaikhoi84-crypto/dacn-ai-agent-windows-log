# Lời cam đoan

Chúng tôi cam đoan đồ án chuyên ngành "Xây dựng AI Agent sử dụng mô hình ngôn ngữ nhỏ phát hiện mối đe dọa dựa trên log Windows" là công trình của nhóm, thực hiện dưới sự hướng dẫn của giảng viên. Các số liệu trong báo cáo do nhóm đo trên log tự thu thập và log công khai đã nêu nguồn, chưa từng được công bố ở nơi khác. Mọi tham khảo đều được trích dẫn trong danh mục tài liệu tham khảo. Phần có công cụ AI hỗ trợ được khai ở trang Khai báo sử dụng công cụ AI.

::: {custom-style="Giua"}
TP. Hồ Chí Minh, ngày 27 tháng 12 năm 2026

Nhóm sinh viên thực hiện

*(Ký và ghi rõ họ tên)*

Phạm Thái Khôi

Trần Trọng Thiên

Nguyễn Châu Anh Dũng
:::

# Bảng phân công công việc

| Thành viên | Công việc thực hiện | Phần báo cáo |
|---|---|---|
| Phạm Thái Khôi 2380601102 (nhóm trưởng) | Lập kế hoạch, gộp mã nguồn; gom phiên, dấu vết bắt buộc, điều phối agent, vòng lặp điều tra, theo dõi trực tiếp, nối chuỗi; chương trình đo và lần đo chính thức; tính lại phép so với Sigma | Mục 2.5, 2.6, Chương 3, Phụ lục A |
| Trần Trọng Thiên 2380602102 | Thu thập và gán nhãn dữ liệu; đọc log Splunk, học mẫu chuỗi; sinh dữ liệu fine-tune; chạy Sigma và ghép với phiên của agent; tạo log T1 trên máy ảo | Chương 1, mục 2.1 đến 2.4, Chương 4, tài liệu tham khảo |
| Nguyễn Châu Anh Dũng 2380600296 | Cài môi trường thu log; gọi SLM qua Ollama, so bốn SLM; fine-tune phi4-mini trên Colab; phân tích lỗi SLM; giao diện; video demo | Mục 3.3, Phụ lục B |

# Khai báo sử dụng công cụ AI

Nhóm có dùng công cụ AI trong cả ba khâu: viết mã nguồn, viết báo cáo và kiểm tra. Nhật ký từng lần dùng nằm trong kho mã nguồn. Bảng dưới đây tóm tắt.

| Công việc | Công cụ | AI làm gì | Nhóm làm gì |
|---|---|---|---|
| Mã nguồn agent | Claude | Viết phần lớn mã của gom phiên, dấu vết, vòng lặp điều tra, theo dõi trực tiếp, chương trình đo theo yêu cầu của nhóm | Quyết định phương pháp, 8 kỹ thuật, dấu vết, ngưỡng; chạy thử, tìm lỗi từ kết quả thật và yêu cầu sửa |
| Học mẫu, dữ liệu, Sigma | Claude | Viết chương trình đọc log, học mẫu, ghép cảnh báo Sigma | Tải và gán nhãn dữ liệu, chạy lại và đối chiếu số |
| Giao diện | ChatGPT, Claude | Viết mã Streamlit; Claude thiết kế lại ngày 26/12/2026 | Chọn chức năng, kiểm thử trên log thật |
| Fine-tune | ChatGPT, Claude | Hướng dẫn và sửa lỗi thiếu bộ nhớ | Chạy huấn luyện trên Colab, đo trước và sau |
| Báo cáo và slide | Claude, ChatGPT | Soạn nháp, vẽ sơ đồ, sửa câu chữ, dựng file Word | Cung cấp số liệu, đọc lại, sửa sai và chịu trách nhiệm nội dung |

Mọi số liệu trong báo cáo lấy từ kết quả chạy thật, không do AI tự nghĩ ra. SLM dùng bên trong agent là phi4-mini chạy trên máy của nhóm, không liên quan tới các công cụ nêu trên.
