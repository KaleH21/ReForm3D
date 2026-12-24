# 03 • Studio nhập ảnh, hiệu chuẩn và xem mô hình

**Phụ thuộc** 02. Thiết kế theo [đặc tả giao diện](../docs/03-UX.md). Hoàn thiện trước với vòng đệm thật. Các loại còn lại đăng ký bảng thuộc tính qua cấu hình khả năng riêng.

## 03.1 • Nhập và chọn phương pháp

- Cho kéo thả hoặc chọn hàng loạt, tiến độ theo từng tệp, thử lại tệp lỗi, không mất tệp hợp lệ. Mỗi ảnh có vai trò dựng, texture, tham chiếu hoặc đối chứng. Ảnh đối chứng bị loại khỏi toàn bộ bước dựng và chọn tham số.
- Xoay ảnh, đổi mặt, sắp xếp, tách sheet thành ô có thể sửa. Lưu vùng cắt và ma trận chuyển giữa ảnh gốc, ảnh đã xoay, ảnh nắn và canvas hiển thị. Khi thay nguồn, đánh dấu mốc cũ cần căn lại.
- Hiện gợi ý về độ nét, vùng cháy, góc thiếu và kích thước chưa có. Cho người dùng xem các vùng nghi ngờ thay vì loại tự động ảnh màu trắng hoặc hình minh họa ít họa tiết.

## 03.2 • Mặt nạ và tỷ lệ

1. Tách nền bằng alpha có sẵn, ngưỡng hoặc GrabCut CPU với vùng người dùng chỉ định. Có cọ giữ/xóa, đa giác, chọn vùng, đảo mask, hoàn tác và xem nền tương phản.
2. Chọn bốn điểm theo thứ tự trên cùng mặt phẳng, nhập tỷ lệ cạnh hoặc hai kích thước đã biết. Loại điểm trùng, tứ giác tự cắt và gần suy biến. Nắn phối cảnh rồi mới đo khoảng cách phẳng. Không áp tỷ lệ này cho vật nhô cao.
3. Cho đặt đoạn chuẩn hai điểm trong ảnh trực diện hoặc đã nắn. Nhập chiều dài dương và đơn vị. Từ chối đoạn quá ngắn, hiển thị tỷ lệ và cho đo thử một đoạn khác. Khi chưa có chuẩn dùng đơn vị tương đối và yêu cầu chọn quy mô trước khi xuất có kích thước vật lý.
4. Nhập số bằng dấu phẩy hoặc chấm thập phân, từ chối dạng mơ hồ. Đổi đơn vị hiển thị không được thay đổi kích thước mô hình.

## 03.3 • Xem và chỉnh sửa

- Tạo bản nháp độ phân giải thấp khi thả tay, bỏ qua phản hồi của lần sửa cũ. Chọn bộ phận qua danh sách, ẩn, khóa, đổi vật liệu, xem mặt cắt hoặc lưới. Đồng bộ lựa chọn giữa phần tử ảnh và cảnh khi có liên kết.
- Khi không có WebGL, yêu cầu backend vẽ ảnh CPU theo góc, zoom, mục ẩn và thời điểm hoạt ảnh. Cache theo phiên bản, vô hiệu khi thay đổi. Cho xoay từng bước bằng phím và chụp góc hiện tại. Khi mất ngữ cảnh WebGL, chuyển về CPU giữ camera và lựa chọn.
- Nhóm một nét cọ hoặc kéo thanh chỉnh thành một bước undo. Tự lưu sau khoảng nghỉ, hiển thị đang lưu, đã lưu hoặc lỗi. Khôi phục sau tải lại. Tách lịch sử thao tác tạm thời khỏi snapshot bền vững.

## Nghiệm thu

Đo một đoạn qua ảnh đã xoay EXIF, crop, zoom, kéo canvas và đổi DPI. Tọa độ lưu không trôi quá 0,5 pixel trong phép thử biến đổi thuận nghịch. Cố lưu khi máy chủ tắt, kết nối lại và kiểm tra không mất thay đổi. Hoàn thành luồng tạo, sửa lỗ, dựng, xoay CPU, xuất và mở lại mà không dùng chuột cho các thao tác có thể thay bằng nhập số.
