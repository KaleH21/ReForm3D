# Ma trận nghiệm thu xuyên suốt

Mỗi mã cần liên kết với test hoặc biên bản thử tay, phiên bản, đầu vào và kết quả thật khi Agent triển khai. Các con số là mục tiêu kiểm thử mẫu, chưa phải hiệu năng hay độ chính xác đã đo.

| Mã | Tình huống và thao tác | Đạt khi | Kế hoạch |
|---|---|---|---|
| CORE-01 | Khởi động sạch, chặn WAN, không GPU, profile mới | Bốn luồng lõi mở, dựng, xoay CPU, lưu và tải GLB | 01, 11 |
| CORE-02 | Đổi độ dày vòng, đọc lại GLB | Kích thước thay đổi đúng tham số, lỗ xuyên và đúng hướng | 01, 04 |
| DATA-01 | Hai tab sửa cùng revision | Tab sau được lưu nhánh hoặc nạp lại, không mất bản trước | 02 |
| DATA-02 | Nhấp chạy hai lần, sửa khi job đang chạy | Chỉ một job cho cùng yêu cầu, kết quả cũ không đè bản mới | 02 |
| DATA-03 | Hủy rồi tắt máy chủ trong khi chạy | Không công bố file dở, không tiến trình mồ côi, thử lại được | 02 |
| DATA-04 | Xoay và đổi thông số khi một job nặng đang chạy | Vẫn nhận ảnh xem thử mới, yêu cầu cũ bị bỏ, job nặng không bị ảnh hưởng | 02 |
| UX-01 | EXIF, crop, zoom, nắn và biến đổi ngược | Sai lệch số học tối đa 0,5 pixel trên mẫu chuẩn | 03 |
| UX-02 | 1366 × 768, 1024 × 768, màn hình nhỏ, bàn phím | Không che hành động, không mất giá trị hoặc kẹt focus | 03 |
| OBJ-01 | Chạy O1 đến O4 | Giữ lỗ và đảo, xoay không nứt, phần khuất gắn nhãn | 04 |
| PROD-01 | Chạy P1 và P2 | Sáu mặt đúng hướng, góc phủ nhãn đúng công thức | 05 |
| PROD-02 | Chạy P3 và P4 | Hai SKU độc lập, cảnh báo thiếu dữ liệu, bộ ảnh xoay đủ góc | 05 |
| ELEC-01 | Chạy E1 đến E3 và E6 | Đúng mặt, bước, UID và điểm chưa rõ được đánh dấu | 06 |
| ELEC-02 | Chạy E4 và E5 | Sai lệch đầu nối round-trip tối đa 0,05 mm trên mẫu, báo phần thiếu | 06, 09 |
| CHAR-01 | Chạy C1 và C2 trên gói lõi | Có avatar chỉnh được khi thiếu mô hình nhận diện | 07 |
| CHAR-02 | Chạy C3 và C4 | Clip, morph, phụ kiện hoạt động sau xuất, không mất skin | 07 |
| PRIV-01 | Chạy C5, kiểm tra sau khởi động lại | Ảnh và mốc người không còn trong kho ứng dụng của dự án đã xóa | 07, 11 |
| SCAN-01 | Chạy O5 và MV1 | Thu được lưới có texture qua quy trình CPU đã ghi công cụ | 08 |
| SCAN-02 | Chạy MV2 và MV3, hủy S4 | Lỗi có giải thích, thử lại từ checkpoint đúng | 08 |
| EXT-01 | STEP, DXF, PCB thật hợp lệ và lỗi | Đúng đơn vị, lỗ và cảnh báo thiếu, đọc lại được | 09 |
| EXT-02 | Clip có che tay và đoạn bước chân | Đúng bên, thời gian, có thể sửa, nạp lại clip khớp rig | 09 |
| EXT-03 | Gói rig nâng cao | Đối chiếu pose và clip trước/sau bake, xác nhận chạy CPU | 09 |
| VAL-01 | Chuẩn 0, thiếu chuẩn, sai số 0,6%, 1% và 5% | Không chia 0, không làm tròn sai kết luận, không gộp điểm | 10 |
| VAL-02 | Đưa ảnh đối chứng vào chỉnh sửa | Gỡ tư cách đối chứng độc lập, báo cần nguồn mới | 10 |
| EXP-01 | Đọc lại GLB của bốn loại và định dạng phụ | Không lỗi validator chưa xử lý, đúng dữ liệu theo profile | 10 |
| EXP-02 | Backup, chuyển thư mục, mở không cache | Không phụ thuộc đường dẫn cũ, giải thích tài nguyên đã loại | 10, 12 |
| SAFE-01 | Tệp hỏng, quá giới hạn, tham chiếu ngoài | Từ chối đúng lý do, không ghi ngoài phạm vi, không gọi WAN | 11 |
| PERF-01 | Lặp 20 lượt sửa, thử hủy và gần đầy đĩa | Có số đo cả cây tiến trình, không tăng cache vô hạn hay mất dữ liệu | 11 |
| REL-01 | Bản cài sạch, nâng cấp, rollback, gỡ | Cài offline được sau chuẩn bị gói, giữ dữ liệu mặc định | 12 |

## Quy ước trạng thái

Mỗi mã nhận một trong bốn kết luận đạt, lỗi, bị chặn, chưa chạy. Không thay điều kiện trước khi có quyết định được ghi lại. Với kiểm thử thủ công, phải ghi ai kiểm, môi trường, ngày và trường hợp quan sát. Các mã không có bằng chứng mặc định là chưa chạy. Báo riêng số test chạy thật và test mô phỏng.
