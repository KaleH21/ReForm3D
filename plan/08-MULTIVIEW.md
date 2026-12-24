# 08 • Quét nhiều góc bằng CPU

**Phạm vi** là vật cứng có họa tiết, sản phẩm và người giữ nguyên tư thế. Với PCB, ưu tiên số đo CAD cho lỗ và chân. Quét không thay thế pinout. Phụ thuộc 04, 05, 07.

## 08.1 • Hướng dẫn chụp và phân loại

- Đề nghị thử 2–3 vòng ở độ cao khác nhau, ảnh liên tiếp chồng lấp khoảng 70–80%, ánh sáng tản, không đổi zoom, có thước chuẩn và thêm góc cho mặt khuất. Đây là gợi ý thử, không phải điều kiện đảm bảo thành công.
- Chọn camera di chuyển quanh vật cố định hoặc vật quay trên bàn. Với bàn xoay, loại đặc trưng nền tĩnh, tránh đánh dấu nền làm mốc tỷ lệ của vật đang quay. Không ghép hai lần lật vật nếu chưa căn được cùng hệ.
- Video chỉ trích các khung sắc nét có góc thay đổi đủ. Cảnh báo khi cơ thể, tóc, vải hoặc bề mặt thay đổi giữa ảnh. Với người, ưu tiên ảnh đồng bộ, phân luồng sang 07 nếu không đủ tính nhất quán.
- Chọn trước ảnh đối chứng không đưa vào dựng, UV hoặc chọn siêu tham số. Để tính sai lệch ở góc mới, dùng camera đã biết hoặc căn bằng mốc độc lập. Nếu không thể căn tin cậy thì chỉ so sánh bằng mắt.

## 08.2 • Quy trình có checkpoint

| Bước | Xử lý | Bằng chứng để tiếp tục |
|---|---|---|
| S0 | Xoay, lọc trùng/mờ, nhóm camera và tạo bản thu nhỏ | Danh sách ảnh hợp lệ, kích thước và phép quy đổi pixel |
| S1 | COLMAP CPU trích đặc trưng, ghép theo trình tự hoặc toàn cặp cho tập nhỏ | Tóm tắt số cặp hợp lệ và các nhóm bị rời |
| S2 | Ước tính camera, điểm thưa, tối ưu đồng thời | Camera đăng ký, đồ thị kết nối và sai số chiếu lại |
| S3 | Khử méo, chuyển camera và ảnh sang bộ MVS | Chiếu lại vài điểm sau chuyển đổi, kiểm trục và tỷ lệ |
| S4 | Chạy cấu hình làm dày đã chứng minh chạy CPU, ví dụ OpenMVS | Điểm dày thật, vùng thiếu, số điểm và RAM |
| S5 | Lọc nhiễu, cắt nền, dựng lưới và xem trước | Mesh có mặt, không chỉ đám mây điểm, có ảnh xem xiên |
| S6 | Căn tỷ lệ, UV và ghép màu, xuất bản gốc và bản nhẹ | Kích thước, manifest, GLB đã đọc lại và báo cáo |

Kiểm tra tùy chọn CPU qua trợ giúp của đúng phiên bản đã khóa, tắt khai thác và ghép bằng GPU. Không dùng bước stereo phụ thuộc CUDA của COLMAP. Nếu bộ làm dày lựa chọn cần GPU, thay bằng bản CPU có phép thử thật. Đánh giá giấy phép trước khi phân phối. Không công bố quét hoàn chỉnh khi chỉ có điểm thưa.

## 08.3 • Tài nguyên, sửa lỗi và phục hồi

- Ước tính dung lượng tại từng bước từ số ảnh và kích thước giải mã, hiển thị trước khi chạy. Chạy thử trên bản giảm kích thước, hạn chế luồng, chia nhóm khi có đủ vùng chung. Đo đỉnh RAM cả các tiến trình con.
- Khi có nhiều cụm camera, vẽ nhóm ảnh và đề nghị chụp nối đúng khoảng trống. Vật trơn hoặc phản chiếu chuyển sang gợi ý mẫu kích thước, không đổi kết quả tự động. Với lỗ thật, không lấp hàng loạt. Vùng vá phải lưu riêng.
- Dùng đoạn dài đã biết trên đối tượng để đổi tỷ lệ và đoạn thứ hai kiểm tra. Nếu không có chuẩn, lưu tỷ lệ tương đối có cảnh báo. Khi thay ảnh phải vô hiệu dữ liệu phụ thuộc, khi chỉ đổi texture không chạy lại S1.
- Hủy trong S4, dọn tệp dang dở, giữ S3 hợp lệ. Thử lại theo cấu hình nhẹ và đối chiếu mã nguồn ảnh, tham số và phiên bản. Log không chứa ảnh, đường dẫn cá nhân hoặc metadata vị trí.

## Nghiệm thu

Bộ MV1 có vật bất đối xứng nhiều họa tiết và ít nhất một số đo độc lập. Xuất mesh thật, xem các góc khuất khác nhau, báo tỷ lệ đăng ký và độ phủ. MV2 là ảnh trùng, nền lấn át hoặc không có thị sai, phải được giải thích thay vì sinh mesh giả. MV3 là người đổi tư thế, phải phát cảnh báo và không tự gắn nhãn game-ready. Đo lại S3 tới S6 sau hủy và xác minh không tái sử dụng checkpoint sai.
