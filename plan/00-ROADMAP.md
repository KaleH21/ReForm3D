# 00 • Lộ trình và điều kiện chuyển mốc

Đích sản phẩm là website cục bộ có bốn cách tạo mô hình, dùng chung một editor và một cơ chế kiểm định. Đọc [quy tắc](../CLAUDE.md) trước khi bắt đầu, lấy việc từ [STATUS](STATUS.md). Mã trong bảng là đơn vị theo dõi. Các mục nhỏ bên trong mỗi kế hoạch có thể được chia tiếp theo ca kiểm thử. Không ấn định thời gian trước khi có số đo từ thử nghiệm ban đầu.

| Mốc | Kế hoạch | Cần trước | Kết quả kiểm tra tại cuối bước |
|---|---|---|---|
| M1 | [01 • Khả thi](01-FEASIBILITY.md) | Không | Ảnh thật → mesh có lỗ → ảnh CPU → GLB đọc lại |
| M1 | [02 • Nền tảng](02-PLATFORM.md) | 01 | Lưu dự án, tác vụ nền, hủy và khôi phục |
| M1 | [03 • Editor](03-STUDIO.md) | 02 | Hoàn thành luồng vòng đệm qua UI, mở lại được |
| M2 | [04 • Đồ vật](04-OBJECTS.md) | 03 | Đùn, xoay, sửa lỗ và phân vùng mặt khuất |
| M2 | [05 • Sản phẩm](05-PRODUCTS.md) | 03, 04 | Hộp, chai và thiết bị, thay nhãn và đo lại |
| M2 | [06 • Điện tử](06-ELECTRONICS.md) | 03, 04 | PCB, linh kiện rời, tọa độ chân khớp GLB |
| M2 | [07 • Nhân vật](07-CHARACTERS.md) | 03 | Người, chibi, thể thao có mesh biến dạng được |
| M3 | [08 • Nhiều góc](08-MULTIVIEW.md) | 04, 05, 07 | Quét thật, căn tỷ lệ, xuất và đánh giá góc giữ lại |
| M3 | [09 • CAD và motion](09-EXTENSIONS.md) | 06, 07 | Nhập CAD và video, có kết quả đã mở lại |
| M3 | [10 • Kiểm định và xuất](10-QUALITY-EXPORT.md) | 04–09 | Kiểm định độc lập và xuất đủ định dạng hợp lệ |
| M4 | [11 • Kiểm thử hệ thống](11-TESTING.md) | 10 | Bốn luồng offline, ca lỗi, số đo tài nguyên |
| M4 | [12 • Bàn giao](12-RELEASE.md) | 11 | Bản cài sạch, tài liệu và bằng chứng tái lập |

## Cách đọc phụ thuộc

Phụ thuộc chỉ thời điểm nghiệm thu cuối. Đưa các kiểm thử, bảo vệ tệp và xuất GLB căn bản vào từ M1. Đừng đợi đến bước 10–11 mới viết. Triển khai hợp đồng adapter trước khi thêm công cụ ngoài. Ở M2, nếu không có gói quét/CAD/motion, giao diện giải thích tình trạng. Ở M3 phải thử thực tế từng gói, kể cả khi bộ cài mặc định bỏ qua gói đó.

## Điều kiện chuyển mốc

- M1. Chạy một bộ ảnh vòng có lỗ theo cả hai hướng, thay độ dày rồi chứng minh GLB thay đổi. Khởi động lại khi lưu dang dở phải khôi phục bản tốt trước đó. Không có yêu cầu mạng bên ngoài.
- M2. Người thử mới có thể chọn đúng loại qua mô tả. Mỗi loại có ít nhất một luồng hoàn toàn thủ công trên CPU. Mọi đầu ra có ghi nguồn thông số. Nhân vật có khung xương và clip, điện tử có điểm nối, sản phẩm có biến thể, đồ vật có hình học thật.
- M3. Kiểm tra đầy đủ trên máy có gói nâng cao và máy chỉ có gói lõi. Cùng dữ liệu sai phải cho lỗi có hướng khắc phục. Kết quả thiếu tham chiếu phải hiện chưa xác minh.
- M4. Cài, tạo bốn dự án, dừng, mở lại, xuất, nhập gói, gỡ ứng dụng giữ dữ liệu. Đối chiếu báo cáo với [ma trận](../docs/05-ACCEPTANCE.md). Chỉ phát hành nội bộ khi không còn lỗi mất dữ liệu, rò dữ liệu hay sai tọa độ chưa được xử lý.

## Quy tắc ưu tiên khi có giới hạn

Duy trì đường chạy lõi khi một công cụ nâng cao gặp lỗi. Nếu thuật toán chậm, đo giai đoạn tốn thời gian, giảm ảnh thử hoặc chia phần việc, giữ độ phân giải gốc cho lần dựng cuối theo lựa chọn. Nếu không đủ bằng chứng hình học, yêu cầu thêm số đo hoặc cho người dùng nhận bản nháp có cảnh báo. Nếu chưa có quyền phân phối một mẫu, tự dựng mẫu đơn giản có cùng chức năng và kiểm thử, không tự tải nguồn bất kỳ.
