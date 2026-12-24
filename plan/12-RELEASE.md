# 12 • Đóng gói và bàn giao

**Phụ thuộc** 11. Mục tiêu là người dùng Windows chưa cài môi trường lập trình có thể mở website cục bộ và sử dụng bốn quy trình chính mà không cần Internet sau cài đặt.

## 12.1 • Tạo bản cài

- Đóng gói frontend đã build, backend, runtime CPU, worker, migration, font, tài nguyên và tài liệu vào bản lõi. Bản chạy không gọi trình quản lý gói khi mở. Ghi dung lượng và cấu hình đã kiểm chứng. Cung cấp quy trình chạy từ nguồn cho nhà phát triển.
- Tạo gói bổ sung cho quét đa góc, CAD, mốc người, xử lý video và Blender. Nếu không được phép đóng gói lại, hướng dẫn lấy từ nguồn chính thức, chuẩn bị trên máy có mạng và nhập từ đĩa. Kiểm tra giấy phép, tính toàn vẹn và tương thích trước khi bật. Cung cấp cách gỡ từng gói mà không xóa dự án.
- Trình khởi chạy kiểm tra thư mục ghi, cổng, trạng thái API, sau đó mở đúng URL loopback. Có lệnh dừng hợp tác, cảnh báo job đang chạy, lưu checkpoint và dọn tiến trình con. Không mở port ra LAN, không tự thêm dịch vụ khởi động cùng hệ thống.
- Tạo danh mục thành phần, giá trị kiểm tra tệp, phiên bản và thông báo bản quyền. Mỗi bản cài ghi phiên bản schema và worker tương ứng. Không kèm ảnh cá nhân, cache thử nghiệm, khóa cục bộ hoặc đường dẫn của nhà phát triển.

## 12.2 • Diễn tập máy sạch

1. Cài vào đường dẫn có khoảng trắng và tiếng Việt, dùng tài khoản thường. Chạy không Node/Python toàn cục, không GPU, không Internet, browser profile mới. Kiểm tra toàn bộ font, mẫu, worker và công cụ có mặt.
2. Tạo bốn mô hình từ mẫu được phép, xuất và mở lại. Cài từng gói nâng cao từ thư mục offline, thực hiện ít nhất một ca thành công và một ca lỗi cho mỗi gói.
3. Sao lưu dự án riêng tư có lựa chọn nguồn rõ ràng. Khôi phục ở thư mục khác. Cài phiên bản mới, giả lập di trú lỗi và phục hồi từ bản sao tương thích. Không để bản cũ ghi trực tiếp vào schema mới.
4. Gỡ ứng dụng, giữ dữ liệu theo mặc định. Khi người dùng chọn xóa dữ liệu, cho xem phạm vi và xác nhận. Không tự xóa tệp ngoài thư mục quản lý hoặc bản sao người dùng đã tải.

## 12.3 • Bộ tài liệu mà Agent phải viết khi có phần mềm

- Hướng dẫn khởi động trong năm bước, cấu hình thực nghiệm, cài gói offline, chọn chế độ CPU và xử lý lỗi cổng.
- Bốn bài thực hành có ảnh chụp giao diện từ bản thật, dữ liệu hợp lệ, thao tác, kết quả kỳ vọng và cách sửa sai. Có hướng dẫn chụp, đo và chuẩn bị sheet nhân vật.
- Hướng dẫn xuất GLB cho Three.js, gắn dây từ pins, dùng clip, morph và socket. Nêu giới hạn STL, STEP, OBJ, từng gói tùy chọn và giấy phép tài nguyên.
- Hướng dẫn sao lưu, nhập lại, di trú, xóa dữ liệu, dọn cache, phục hồi sau lỗi. Ghi nơi tệp nằm và phạm vi bản sao lưu.
- Báo cáo phát hành nêu phiên bản, hệ điều hành đã thử, bảng ca đạt/lỗi/chưa thử, số đo, hạn chế còn lại và hướng khôi phục. Đối chiếu từng mã trong ma trận. Không công bố đạt độ chính xác phổ quát.

**Hoàn tất** khi có bằng chứng tái lập từ bản cài, đầy đủ các mốc, không còn lỗi chặn và người thử có thể thao tác theo tài liệu mà không cần can thiệp vào mã nguồn.
