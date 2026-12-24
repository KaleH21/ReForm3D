# 11 • Kiểm thử hệ thống trên máy không GPU

**Phụ thuộc cuối** 10. Bắt đầu viết mỗi test khi thêm tính năng. Dùng [ma trận nghiệm thu](../docs/05-ACCEPTANCE.md) làm chỉ mục. Mỗi ca có mẫu, điều kiện ban đầu, bước, kỳ vọng và bằng chứng. Không yêu cầu mạng bên ngoài để chạy lại.

## 11.1 • Tầng tự động

- Đơn vị. Ma trận thuận/nghịch, ảnh EXIF, mm/m, vòng ngoài và lỗ, tính bước chân, hướng pháp tuyến, UV trụ, biến đổi khớp, trọng số, IoU và mẫu số 0. Dùng dữ liệu sinh có seed cố định và các giá trị ranh giới.
- Hợp đồng. Kiểm tra frontend và backend hiểu cùng schema, từ chối trường không hợp lệ, duy trì khả năng đọc dự án cũ. Lập fixture revision cũ và kiểm tra di trú hai lần không làm nhân bản dữ liệu.
- Tích hợp. Dùng SQLite và thư mục tạm thật, bộ ghi thật và tiến trình thật cho ca nghiệm thu. Giả lập lỗi có kiểm soát cho disk full, mất worker, lỗi giải mã, tác vụ quá giờ. Không tính mock thay cho test adapter.
- Trình duyệt. Chạy Playwright trên profile sạch, chặn mạng ngoài loopback, vô hiệu WebGL và tăng tốc. Kiểm chứng khả năng bị tắt, phụ thuộc backend không chọn thiết bị GPU. Kiểm tra tải tệp, hiển thị tiếng Việt, mở lại sau reload và bàn phím.
- Hình ảnh. So output CPU với mẫu đã duyệt theo tolerance, xác minh độc lập bằng dấu bất đối xứng và đại lượng hình học. Không dùng so pixel tuyệt đối trên phần cứng khác nhau cho ảnh có khử răng cưa.

## 11.2 • Bốn hành trình người dùng

1. Đồ vật. Nhập ảnh vòng → tạo lỗ → sửa dày → hủy → dựng lại → tải GLB → đo lỗ trong bộ đọc độc lập.
2. Sản phẩm. Nhập chai → đặt đường kính → dán nhãn → nhân đôi SKU → sửa nhãn → xuất PNG và GLB → mở hai biến thể cạnh nhau.
3. Điện tử. Nhập bo hai mặt → kiểm lỗ lệch → đặt dãy chân → đổi hướng tên → xuất → đặt hai đầu dây → xoay và kiểm vị trí.
4. Nhân vật. Nạp mẫu và ảnh có quyền → đặt mốc tay → đổi tỷ lệ và áo → kiểm pose → gắn phụ kiện → xuất GLB → mở clip và morph khi không có WebGL.

Chạy trên gói lõi và gói đủ. Gói đủ còn phải qua MV1–MV3, CAD, motion và phục hồi checkpoint. Thử tắt tùy chọn đồ họa giữa phiên. Kiểm tra sau khi di chuyển thư mục dự án sang máy khác không phụ thuộc đường dẫn cũ.

## 11.3 • Hiệu năng và sự cố

| Hồ sơ đề xuất | Dữ liệu thử | Cần báo cáo |
|---|---|---|
| Nhẹ | 2 luồng, mô phỏng giới hạn RAM 8 GB nếu có thể, preview 512 px | RAM toàn cây, thời gian tới preview, độ trễ hủy |
| Thường | 4 luồng, 16 GB nếu có, 6 ảnh sản phẩm | Độ trễ kéo chỉnh, dung lượng cache, thời gian xuất |
| Quét | Tập nhỏ rồi tăng số ảnh theo khả năng | Thời gian từng bước, đĩa tạm, đỉnh RAM và tỷ lệ camera đăng ký |
| Nhân vật | Clip ngắn, nhiều pose, đổi đồ 20 lần | Bộ nhớ sau giải phóng, khung vẽ/giây, số skin và clip giữ được |

Tách lần chạy lạnh và 3 lần ấm để tìm chậm bất thường. Với tương tác lặp nhiều lần, lấy ít nhất 30 quan sát nếu báo P95. Mục tiêu thiết kế ban đầu là UI nhận thao tác hủy trong 1 giây và lịch sử 20 lượt chỉnh không làm tăng vô hạn bộ nhớ. Ghi cấu hình thật và kết quả thô. Không nội suy thành lời hứa cho máy chưa thử.

## Điều kiện dừng phát hành

Không phát hành khi có rò nguồn ra ngoài, mất bản tốt, hỏng tọa độ hoặc đơn vị, rig biến thành mesh tĩnh, job báo thành công giả, phụ thuộc GPU hoặc buộc có tài khoản. Mỗi vấn đề chặn phải có test tái hiện và kết quả sau sửa. Ca không chạy được ghi rõ môi trường thiếu và giữ trạng thái chưa xác minh.
