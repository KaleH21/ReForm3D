# CPU, vận hành offline và quyền riêng tư

## Hồ sơ chạy

| Hồ sơ | Bắt buộc có | Khi thiếu |
|---|---|---|
| Lõi CPU | Nhập ảnh, đường viền, khối, mẫu sản phẩm, PCB, avatar có rig, xem ảnh chiếu CPU, GLB, báo cáo | Báo lỗi thiết lập, không mở studio ở trạng thái giả |
| Scan | Bộ ghép CPU, MVS CPU, UV và kiểm tra máy | Giữ đường dựng bằng tay |
| CAD | Bộ đọc solid, DXF, KiCad khi dùng PCB | Giữ mô hình mesh, chặn STEP nếu không có solid |
| Motion | Giải mã video CPU, mốc, retarget, bộ ghi clip | Đặt mốc và khung hình bằng tay |
| Xem tăng tốc | WebGL khả dụng và người dùng bật | Tự trở về CPU, không mất dữ liệu |

## Giới hạn khởi đầu để đo

Mặc định một job nặng, tổng hai luồng cho thư viện toán và xử lý ảnh, gồm một cho worker tương tác và một cho worker nặng, preview 512 px cạnh dài, có thể hạ 256 px. Không nhân số luồng của các thư viện lồng nhau. Theo dõi RAM toàn cây tiến trình, file tạm, giới hạn từng adapter. Ảnh RGBA 4.000 × 3.000 cần khoảng 48 MB cho một buffer 8 bit mỗi kênh, chưa gồm bản sao, float, mask và cache. Đọc tuần tự và dùng thumbnail khi xem thư viện.

Đề xuất ban đầu tối đa 32 MiB và 40 megapixel mỗi ảnh, 200 ảnh mỗi lô, video thử tối đa 2 phút và 500 MiB. Đặt cấu hình riêng cho các gói dự án, tệp CAD và ảnh đã giải nén. Giới hạn là chính sách ban đầu có thể thay đổi sau benchmark. Hiện giới hạn trước khi chọn và cho chia lô. Kiểm tra tổng tài nguyên dự kiến độc lập với giới hạn từng tệp. Khi gần đầy, dừng nhận job mới, giữ bản đã lưu và cho người dùng quản lý cache.

## Bảo vệ dữ liệu và máy cá nhân

1. Chỉ bind loopback, kiểm tra Host và Origin, không CORS đại trà. Dùng phiên nội bộ và bảo vệ yêu cầu thay đổi trạng thái kể cả từ website khác. Không dùng API key do người dùng cung cấp. Từ chối kết nối tới tài nguyên mạng trong quá trình xử lý.
2. Xem tệp nhập là dữ liệu không tin cậy. Kiểm tra chữ ký định dạng, kích thước thực sau giải nén, số mục, độ sâu, kích thước hình học và thời lượng. Từ chối đường dẫn tuyệt đối, thoát thư mục, symlink, file trùng sau chuẩn hóa, tham chiếu URI ngoài và nội dung thực thi. Không hiển thị SVG/HTML chưa làm sạch trực tiếp.
3. Chạy công cụ bằng danh sách đối số được cho phép, giới hạn thời gian, bộ nhớ và thư mục làm việc. Vô hiệu script tự chạy. Không dùng chuỗi lệnh do người dùng cung cấp. Tách tài nguyên gói chính thức khỏi tệp dự án. Dọn thư mục tạm theo ID job, không quét xóa dữ liệu bên ngoài.
4. Xử lý ảnh, video và mốc người tại máy. Thumbnail và bản xuất loại GPS cùng metadata cá nhân không cần thiết. Không ghi ảnh, mốc khuôn mặt, đường dẫn riêng hoặc nội dung nhãn vào log chẩn đoán. Nhật ký dùng ID và mã lỗi.
5. Đặt rõ thời hạn cache và lựa chọn nguồn trong backup. Khi xóa dự án, xác nhận tên và dung lượng, dừng worker, loại chỉ mục, ảnh, mốc, dẫn xuất, checkpoint cùng bản xuất do ứng dụng quản lý. Thử lại nếu tệp đang khóa. Nêu rõ bản tải xuống, backup ngoài ứng dụng và dữ liệu được người dùng nhân bản có thể còn tồn tại. Không tuyên bố xóa vật lý an toàn khỏi SSD.
6. Chạy bản đóng gói trong môi trường chặn kết nối ra ngoài, ghi danh sách yêu cầu thực của frontend và tiến trình con. Kiểm thử khởi động lạnh, cache trống, tất cả module và luồng báo lỗi. Không coi việc DevTools chỉ thấy localhost là bằng chứng đủ cho backend.

## Danh mục quyền sử dụng

Lưu tên, tác giả, URL, phiên bản, điều khoản, quyền sửa đổi/phân phối, thông báo phải kèm và trạng thái duyệt cho thư viện, executable, model weights, dữ liệu, ảnh, font và mẫu 3D. Xem riêng nghĩa vụ của công cụ như OpenMVS, Blender và cấu hình FFmpeg thực tế. Không suy ra công cụ miễn phí cho phép tái phân phối mọi tài nguyên. Khi chưa rõ quyền, để ngoài gói và thay bằng nguồn có quyền đã xác minh.
