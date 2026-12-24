# 05 • Sản phẩm, nhãn và biến thể thương mại

**Mục đích** là dựng mẫu có kích thước kiểm soát được để xem chi tiết, đổi màu, thay nhãn và tạo ảnh giới thiệu. Phụ thuộc 03–04. Chọn Đồ vật nếu chỉ cần quét hình dáng. Chọn Điện tử nếu cần tọa độ chân và lỗ lắp.

## 05.1 • Thiết lập dữ liệu

- Tạo sản phẩm gốc với tên, mã nội bộ, đơn vị, phiên bản hình học. Nhận ảnh trước, sau, bên, trên, dưới, ảnh chéo kiểm tra và artwork nhãn phẳng. Hướng dẫn chụp ánh sáng tản, khóa tiêu cự, tránh bóng gắt và lưu một ảnh đọc được chữ.
- Nhập rộng, cao, sâu hoặc đường kính, cao thân, đường kính cổ và nắp. Đặt tên rõ cho mỗi kích thước. Xác nhận có tính phần nhô ra hay không. Nếu hai nguồn mâu thuẫn, hiện chênh lệch và cho chọn nguồn gốc từng số đo.
- Tách lớp hình học, vùng in, màu vật liệu, hiệu ứng sáng. Giữ ảnh gốc, bản đã nắn và các điểm neo. Không tái tạo chữ bằng OCR nếu người dùng đã có artwork. Không tự sáng tác chữ bị khuất.

## 05.2 • Ba bộ dựng

| Mẫu | Công thức và thao tác | Lỗi cần phát hiện |
|---|---|---|
| Hộp | Dựng hộp theo ba trục, đặt bán kính cạnh, chọn thứ tự sáu mặt, căn bốn góc riêng từng mặt | Tráo mặt trái/phải, chữ ngược, bo quá nửa cạnh ngắn |
| Chai hoặc lọ | Dựng thân từ spline bán kính theo cao độ, tách cổ và nắp, đặt đường nối ở mặt khuất, chọn vùng dán nhãn | Nhãn đè vai chai, đường viền co giãn, nắp lệch trục |
| Thiết bị | Thân bo cạnh, khối phụ, nút, khe, cổng, màn hình và logo có transform riêng | Chi tiết nổi sai bên, nút chìm, bề mặt trùng gây nhấp nháy |

Với sản phẩm phản chiếu hoặc trong suốt, ưu tiên mẫu đo kích thước, tách phản chiếu khỏi ảnh màu khi có thể. Nếu dùng quét cho hình dáng bất quy tắc, lưu bản nguồn và bộ phận chỉnh riêng. Không tuyên bố phục hồi chính xác chiết suất hoặc bề mặt khuất từ ảnh đơn.

## 05.3 • Texture và biến thể

1. Với mặt phẳng, nắn bốn góc. Với nhãn trụ, suy ra tọa độ ngang từ góc quanh trục và dọc từ chiều cao, cho chỉnh góc bắt đầu, chiều quay và tỷ lệ bao phủ. Chỉ chiếu phần nhìn thấy, không kéo một ảnh chính diện quanh toàn bộ chai.
2. Kiểm tra artwork bằng nhãn bất đối xứng có mũi tên, ký tự và ô màu. Cho người dùng xem đường nối, lề, độ nét và vùng chưa phủ. Cho đổi ảnh, cắt, xoay, dịch và hoàn tác mà không dựng lại khối.
3. Khai báo các vùng thân, kim loại, nhựa, nhãn, kính. Màu nền theo sRGB, dữ liệu độ nhám và kim loại trong không gian tuyến tính. Chế độ xem CPU tối giản ghi rõ giới hạn với kính và phản chiếu, không làm mất thuộc tính vật liệu khi xuất.
4. Nhân bản SKU bằng tham chiếu bất biến tới hình học và lớp thay đổi riêng. Sửa biến thể không ảnh hưởng bản gốc. Khi hình học gốc đổi phiên bản, cho xem trước ảnh hưởng trước khi áp vào biến thể.
5. Cố định camera, nền, kích thước ảnh và ánh sáng khi so giữa SKU. Xuất PNG nền trong, ảnh chính diện, góc 3/4 và bộ ảnh xoay có số bước tùy chọn. Với 24 góc, dùng bước 15°, không lặp ảnh 360°.

## 05.4 • Nghiệm thu

- P1. Hộp thử 120 × 60 × 35 mm có sáu mặt đánh dấu khác nhau. Đọc lại GLB theo đúng quy ước trục, dùng ảnh chéo chưa nắn để phát hiện nhầm mặt. Đổi bo, đảm bảo kích thước ngoài được giữ.
- P2. Chai trụ đường kính 60 mm, nhãn rộng 120 mm. Góc phủ dự kiến khoảng 229,18°. Đổi đường nối, chữ không bị lật, nhãn không tràn lên cổ. Vùng thiếu ảnh phải hiện trong báo cáo.
- P3. Thiết bị có nút lệch về một phía. Tạo hai SKU đổi màu và nhãn. So dữ liệu hình học chuẩn hóa phải giống nhau, texture phải khác nhau. Xuất hai gói, mở lại từng gói và kiểm tra không tham chiếu nhầm tài nguyên.
- P4. Thử ảnh phản sáng mạnh, thiếu mặt đáy, artwork quá nhỏ. Cho sửa hoặc chấp nhận bản nháp có cảnh báo. Phải có chỉ báo vùng chưa kiểm chứng trong dự án và báo cáo, không đóng dấu lên ảnh thương mại.
