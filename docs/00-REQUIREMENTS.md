# Yêu cầu nghiệp vụ

Tài liệu này trả lời sản phẩm phục vụ ai, phải làm gì và không làm gì. Chi tiết từng tính năng nằm ở [plan/](../plan/00-ROADMAP.md), điều kiện đạt nằm ở [ma trận nghiệm thu](05-ACCEPTANCE.md).

## Bài toán

Người dùng có ảnh của một vật và cần mô hình 3D dùng được ngay: đúng kích thước, sửa được, mở được trong công cụ khác. Họ dùng laptop phổ thông, không có GPU mạnh, không muốn tạo tài khoản hay gửi ảnh lên mạng.

## Người dùng

Mỗi bản cài phục vụ một người trên một máy, không có phân quyền. Bốn nhóm dưới đây suy ra từ bốn quy trình, chưa qua phỏng vấn.

| Nhóm | Cần | Loại dự án | Thành công là |
|---|---|---|---|
| Người làm đồ, in 3D | Dựng lại vật đơn giản từ ảnh | Đồ vật | Lỗ và độ dày đúng, xuất STL được |
| Người bán hàng | Mẫu để giới thiệu, đổi nhãn nhanh | Sản phẩm | Nhiều SKU cùng một hình học, có bộ ảnh xoay |
| Người dạy và học IoT | Linh kiện nối dây được trong IoTLab 3D | Điện tử | Đầu dây bám đúng đầu chân |
| Người làm game | Avatar có xương và chuyển động | Nhân vật | GLB giữ skin, clip, morph |

## Phạm vi

**Không làm:** nhiều người dùng, đồng bộ đám mây, ứng dụng di động, mô phỏng điện, sinh mô hình bằng dịch vụ ngoài, nhận dạng người, cam kết giống 99–100% từ một ảnh, phục hồi chính xác mặt chưa chụp.

**Gói lõi** gồm bốn quy trình thủ công chạy trọn vẹn bằng CPU. **Gói nâng cao** gồm quét nhiều góc, CAD, chuyển động từ video và Blender; người dùng cài riêng nhưng bản bàn giao vẫn phải có và phải được kiểm thử.

## Yêu cầu chức năng

| Mã | Người dùng có thể | Kế hoạch | Nghiệm thu |
|---|---|---|---|
| FR-01 | Tạo, tìm, đổi tên, nhân bản, mở lại, xóa dự án | 02 | DATA-01, PRIV-01 |
| FR-02 | Nhập nhiều ảnh, gán mặt và vai trò, giữ ảnh đối chứng riêng | 03 | UX-01, SAFE-01 |
| FR-03 | Tách nền, sửa đường viền và lỗ, nắn phối cảnh, đặt tỷ lệ | 03 | UX-01 |
| FR-04 | Hoàn tác, tự lưu, xử lý khi hai tab cùng sửa | 02, 03 | DATA-01, UX-02 |
| FR-05 | Xem mô hình từ nhiều góc khi không có WebGL | 01, 03 | CORE-01, DATA-04 |
| FR-06 | Chạy, theo dõi, hủy, thử lại tác vụ dựng | 02 | DATA-02, DATA-03 |
| FR-07 | Dựng đồ vật bằng đùn, xoay biên dạng hoặc ghép khối | 04 | CORE-02, OBJ-01 |
| FR-08 | Dựng hộp, chai, thiết bị; dán nhãn; quản lý SKU | 05 | PROD-01, PROD-02 |
| FR-09 | Dựng PCB và linh kiện rời, đặt chân, xuất `pins.json` | 06 | ELEC-01, ELEC-02 |
| FR-10 | Chỉnh avatar, thay đồ, xem clip, xuất kèm rig | 07 | CHAR-01, CHAR-02 |
| FR-11 | Quét vật từ nhiều ảnh | 08 | SCAN-01, SCAN-02 |
| FR-12 | Nhập STEP, DXF, KiCad; xuất STEP từ solid thật | 09 | EXT-01 |
| FR-13 | Biến video thành clip, dùng rig nâng cao | 09 | EXT-02, EXT-03 |
| FR-14 | So với ảnh và số đo đối chứng, đọc báo cáo | 10 | VAL-01, VAL-02 |
| FR-15 | Xuất GLB, OBJ, STL; sao lưu và khôi phục gói dự án | 10 | EXP-01, EXP-02 |
| FR-16 | Cài, nâng cấp, gỡ mà không mất dữ liệu | 12 | REL-01 |

## Quy tắc nghiệp vụ

| Mã | Quy tắc |
|---|---|
| BR-01 | Loại dự án chọn khi tạo và không đổi. Đổi phương pháp dựng tạo revision mới. |
| BR-02 | Kết quả gắn với đúng revision đã sinh ra nó. Kết quả cũ vẫn xem được, có nhãn "bản cũ". |
| BR-03 | Mỗi thông số có nguồn: đo trực tiếp, tài liệu, suy từ ảnh, người dùng đặt, ước lượng từ mẫu, chưa biết. |
| BR-04 | Người dùng xác nhận một ước lượng không biến nó thành số đo độc lập. |
| BR-05 | Ảnh đối chứng không tham gia dựng, texture hay chọn tham số. Đã dùng để chỉnh thì mất tư cách đối chứng. |
| BR-06 | Chưa có tỷ lệ thật thì dùng đơn vị tương đối; phải xác nhận kích thước quy ước trước khi xuất GLB. |
| BR-07 | Mục tiêu "dưới 1%" xét riêng từng kích thước có số đo độc lập. Đúng 1% là chưa đạt. Không gộp trung bình. |
| BR-08 | Thiếu dữ liệu quét thì báo lỗi. Không tự đổi quét thành đùn khối. |
| BR-09 | STEP chỉ xuất từ solid CAD còn khớp với revision. |
| BR-10 | Mỗi chân có UID riêng, kể cả khi trùng nhãn như GND. Chức năng chưa biết để trống. |
| BR-11 | Ảnh hoặc video người thật cần xác nhận quyền sử dụng trước khi xử lý. |
| BR-12 | Xóa dự án xóa cả nguồn, mốc, cache và bản xuất nội bộ. Bản người dùng đã tải ra ngoài không bị ảnh hưởng. |
| BR-13 | Bản quét tĩnh của người chỉ được gọi là nhân vật chơi được sau khi có rig và qua kiểm tra. |

## Yêu cầu phi chức năng

| Nhóm | Yêu cầu |
|---|---|
| Nền tảng | Windows 10/11 x64, Chromium. Linux cho phát triển và kiểm thử |
| Tài nguyên | Mặc định một tác vụ nặng, tổng hai luồng tính toán. Cấu hình tối thiểu chỉ công bố sau khi đo |
| Phản hồi | Nhận lệnh hủy trong 1 giây. Xem thử vẫn chạy khi đang dựng |
| Bền vững | Tắt đột ngột không làm mất revision hay bản xuất đã lưu |
| Riêng tư | Không kết nối ra ngoài loopback khi chạy |
| Ngôn ngữ | Giao diện và lỗi bằng tiếng Việt, mã nguồn bằng tiếng Anh |
| Tiếp cận | Thao tác được bằng bàn phím và nhập số, không chỉ dựa vào màu |

## Thuật ngữ

Dùng đúng cột "Trong mã" khi đặt tên. Không tạo từ đồng nghĩa.

| Giao diện | Trong mã | Nghĩa |
|---|---|---|
| Dự án | `Project` | Một mô hình và toàn bộ dữ liệu của nó |
| Loại | `ProjectKind` | `object`, `product`, `electronics`, `character` |
| Nguồn | `Asset` | Tệp gốc đã nhập, bất biến |
| Góc nhìn | `View` | Một cách dùng nguồn: mặt, vai trò, crop, mask, mốc |
| Vai trò ảnh | `ViewRole` | `build`, `texture`, `reference`, `check` (đối chứng) |
| Số đo | `Measurement` | Giá trị kèm đơn vị, nguồn, độ bất định |
| Bản nháp | `Draft` | Trạng thái đang sửa, được tự lưu |
| Phiên bản | `Revision` | Bản chụp bất biến của bản nháp |
| Công thức | `Recipe` | Phương pháp và tham số dựng theo loại |
| Tác vụ | `Job` | Việc chạy nền |
| Cảnh | `Scene` | Kết quả dựng nội bộ, đủ mesh, vật liệu, rig, chân |
| Kết quả | `Artifact` | Tệp đã kiểm tra và công bố |
| Biến thể | `Variant` | Một SKU dùng chung hình học gốc |
| Gói nâng cao | `Engine` | Công cụ ngoài cài riêng |

## Câu hỏi còn mở

Chưa có câu trả lời thì làm theo cột giữa.

| Câu hỏi | Mặc định tạm | Cần chốt trước |
|---|---|---|
| Tự lưu có tạo phiên bản không? | Không. Tự lưu ghi bản nháp; phiên bản sinh ra khi bấm lưu hoặc khi dựng | M1.9 |
| Ưu tiên loại nào trước trong M2? | Theo thứ tự 04, 05, 06, 07 | M2 |
| Bản cài có phát hành cho người khác không? | Coi như có, nên xét quyền phân phối từ đầu | 01 |
