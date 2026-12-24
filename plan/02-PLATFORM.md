# 02 • Nền tảng dự án, tác vụ và phục hồi

**Phụ thuộc** 01. Xem [hợp đồng dữ liệu](../docs/02-CONTRACTS.md). Kết quả phải dùng được từ trình duyệt tới tệp trên đĩa và trở lại sau khi khởi động lại.

## 02.1 • Khởi động

1. Xây dựng workspace theo [bản đồ mã nguồn](../docs/01-ARCHITECTURE.md). Tách phiên bản môi trường phát triển và chạy bản đóng gói. Bản chạy phục vụ web cùng nguồn với API trên loopback. Nếu cổng bận, thử cổng được cấp động, hiển thị địa chỉ chính xác.
2. Tạo thư mục dữ liệu theo người dùng OS, thử ghi tệp nhỏ và kiểm tra dung lượng. Khởi tạo SQLite, bật ràng buộc khóa ngoại, ghi phiên bản schema, tạo bản sao trước di trú. Nếu di trú lỗi, mở chế độ đọc và hướng dẫn khôi phục.
3. Trả trạng thái lõi và từng gói. Khi backend dừng giữa phiên, giữ thay đổi chưa gửi, ngăn thao tác tạo job trùng và báo cách kết nối lại.

## 02.2 • Dự án và tệp

- Lập danh sách dự án có phân trang, lọc theo loại, ngày sửa, dung lượng, trạng thái. Cho tạo, đổi tên, nhân bản, lưu phiên bản và xóa. Tên hiển thị không trở thành đường dẫn vật lý.
- Nhập nhiều ảnh theo luồng ghi tạm, kiểm giới hạn byte, nhận diện định dạng qua nội dung, thử giải mã có giới hạn pixel và số khung. Ghi nguồn bất biến, tạo dẫn xuất xoay đúng hướng, thumbnail gỡ metadata nhạy cảm. Trùng trong dự án thì cho tái dùng và đổi vai trò.
- Tự lưu ghi bản nháp. Bấm lưu hoặc bắt đầu dựng thì chốt bản nháp thành phiên bản bất biến có parent, theo [hợp đồng](../docs/02-CONTRACTS.md#bản-nháp-và-phiên-bản). Nếu hai tab cùng lưu từ một bản nháp, trả xung đột, cho lưu thành phiên bản riêng hoặc nạp lại. Không ghi đè âm thầm. Nhân bản dự án riêng tư phải tách vòng đời xóa.

## 02.3 • Hàng đợi

- Tiến trình API là nơi duy nhất ghi SQLite. Nó dùng giao dịch ngắn để nhận job rồi khởi chạy worker nặng. Xem thử và việc ngắn chạy ở worker tương tác, không vào hàng đợi này. Gắn ID lần thử, snapshot bất biến, danh sách nguồn, tham số và phiên bản công cụ. Nhấn chạy hai lần cùng yêu cầu chỉ tạo một job.
- Mỗi bước ghi nhật ký đã lược bỏ nội dung ảnh và checkpoint đủ kiểm tra. Phát sự kiện theo thứ tự tăng. Khi mất kết nối, trình duyệt xin lại từ số cuối, nếu không còn lịch sử thì đọc trạng thái hiện tại.
- Hủy khi đang chờ phải bỏ khỏi queue. Khi đang chạy, yêu cầu dừng hợp tác, sau thời gian chờ có giới hạn dừng cả cây tiến trình thuộc job. Lưu kết quả vào thư mục tạm riêng, kiểm tra rồi mới công bố nguyên tử. Nếu hủy thắng trước commit thì không công bố. Nếu đã commit thì trả trạng thái thành công thật.
- Khi khởi động lại, đánh dấu phiên đang chạy mất worker là gián đoạn. Xác minh checkpoint và phiên bản trước khi dùng lại, nếu lệch hãy khởi chạy mới từ bước an toàn. Không chạy hai bản dựng cùng lúc trên cấu hình nhẹ.

## Nghiệm thu

Xoay mô hình khi một job nặng đang chạy. Tắt backend giữa lần ghi mesh, chạy lại, kiểm tra thư viện vẫn trỏ bản tốt. Gửi yêu cầu trùng, đổi thông số giữa lúc chạy, hủy ở queue và khi tiến trình con hoạt động. Xóa bản sao và kiểm tra bản gốc. Thử thư mục chỉ đọc, tên chứa dấu, đĩa gần đầy và hai tab tranh chấp.
