# 06 • Linh kiện điện tử và tích hợp IoTLab 3D

**Đầu ra trọng tâm** là mô hình GLB có thể cắm dây theo vị trí chính xác, dữ liệu chân có nguồn và báo cáo kích thước. Phụ thuộc 03–04. Xử lý ảnh trước, nhập thiết kế kỹ thuật theo [09](09-EXTENSIONS.md). Không mô phỏng hành vi điện trong phạm vi bộ dựng.

## 06.1 • Chọn họ linh kiện và nguồn

- Bo mạch hoặc module. Nhập hãng, mã, revision, ảnh hai mặt, ảnh cạnh, kích thước, vị trí lỗ và pinout đúng biến thể. Lưu tham chiếu tài liệu theo tên, trang và ngày, không tự tải URL. Cho đính kèm PDF làm tài liệu tham chiếu, nhập số đo và tên chân có xác nhận.
- Linh kiện rời. Có mẫu điện trở xuyên lỗ, LED, tụ, IC hai hàng, header đực/cái và nút nhấn. Tham số tối thiểu gồm kích thước thân, chiều dài chân, số hàng, bước, hướng, vị trí chân 1. Đánh dấu cực tính chưa biết đến khi có xác nhận.
- Xếp nguồn theo độ phù hợp với đúng revision. Ưu tiên file thiết kế và bản vẽ hãng có số đo, sau đó đo thực tế, rồi ảnh đã nắn. Khi mâu thuẫn, hiển thị hai giá trị và cho quyết định từng trường. Không mặc định mọi bo ESP32 giống nhau hoặc luôn dùng bước 2,54 mm.

## 06.2 • Căn PCB và lắp cụm

1. Dùng mm. Gốc mặc định ở tâm mặt trên PCB, X sang phải, Y lên trên trong ảnh top đã duyệt, Z hướng ra khỏi mặt linh kiện. Độ dày đi theo Z âm. Lưu phép đổi sang glTF theo hợp đồng chung.
2. Nắn mặt top từ các điểm chuẩn đồng phẳng. Căn mặt bottom bằng cặp điểm tương ứng, cho thử phản chiếu và xoay. Kiểm tra bằng lỗ lệch tâm hoặc dấu chân 1 ngoài các mốc đã dùng. Đánh dấu chưa xác nhận khi đối xứng không phân biệt được.
3. Phát hiện biên bo, bo góc, khe, lỗ khoan. Cho phân loại lỗ lắp, via, pad và vùng không khoan. Dùng đường kính thật khi có. Không biến mọi vòng tròn in thành lỗ.
4. Dựng substrate, mask, chữ in và lớp ảnh hai mặt. Tách chip, cổng, header, antenna, nút, cụm SMD theo vùng chọn, chiều cao và mẫu. Với chi tiết đã dựng nổi, tránh in bóng hoặc bản sao của chi tiết lên lớp nền. Cho sửa vị trí bằng số và căn lưới.
5. Giảm mesh cho SMD rất nhỏ ở mức xa, giữ nguyên tâm điểm bắt dây và ID. Nhóm đối tượng cùng loại để tối ưu, lưu liên kết từng instance. Khi xuất STL, nêu rõ phần điện và vật liệu bị mất.

## 06.3 • Dãy chân và dữ liệu nối dây

- Chọn đầu A, cuối B và số chân n. Nếu n lớn hơn 1, bước bằng độ dài AB chia cho n trừ 1, tâm thứ i ở A cộng i phần của đoạn chia đều, i chạy từ 0 đến n trừ 1. Với n bằng 1 chỉ cần A. Cho khóa bước và suy ra B. Nếu vừa khóa bước vừa khóa B mâu thuẫn, yêu cầu chọn lại.
- Với hai hàng, nhập khoảng cách tâm hàng và hướng đánh số riêng. Có thao tác đảo thứ tự tên mà không lật hình học. Cho xem trùng vị trí, thiếu chân, chân khuyết có chủ ý và sai số tích lũy ở chân cuối.
- Mỗi chân có UID ổn định khác với nhãn hiển thị. Hai chân GND có UID riêng. Lưu vị trí đầu tiếp xúc, hướng cắm chuẩn hóa, đơn vị, hệ trục, node cha, tên tín hiệu, chức năng chính, nguồn và trạng thái xác minh. Chưa biết để trống giá trị điện. Không gán tự động GPIO, điện áp hay cực tính theo thứ tự.
- Xuất pins.json có phiên bản schema và ID revision trùng GLB. Tọa độ chuẩn trong tệp tính theo gốc model glTF, đơn vị mét, không nhân lại transform node. Nếu kèm tọa độ CAD, lưu dưới trường và hệ khác. IoTLab 3D hiện dùng mm, nên cần phép đổi nêu trong [hợp đồng](../docs/02-CONTRACTS.md#pinsjson-và-iotlab-3d). Kiểm tra sau khi xoay, tịnh tiến và đổi tỷ lệ toàn model trong viewer bằng một đường dây thử.

## 06.4 • Bài nghiệm thu bắt buộc

| ID | Thiết lập thử độc lập | Kỳ vọng |
|---|---|---|
| E1 | Bo giả lập 50 × 30 × 1,6 mm, lỗ lệch, mặt sau có chữ | Đúng hướng, lỗ xuyên, thân không trôi sau đổi ảnh |
| E2 | Hai hàng 8 chân, bước 2,54 mm | 16 UID, nhịp đầu cuối 17,78 mm mỗi hàng, không tính nhầm thành 8 khoảng |
| E3 | Một chân duy nhất, hai nhãn GND và một tên chưa biết | Không chia cho 0, nhãn lặp hợp lệ, không tự gán vai trò |
| E4 | Đọc lại GLB và pins sau tối ưu, xoay 90° và di chuyển | Điểm đầu dây bám đầu tiếp xúc, lệch số học tối đa 0,05 mm với mẫu thử |
| E5 | Thiếu model USB khi nhập thiết kế | Liệt kê bộ phận thiếu, khối thay thế có nhãn, không báo đủ |
| E6 | LED hai chân và IC hai hàng | Giữ hướng đánh dấu, số chân và lựa chọn xác minh khi mở lại |

Bàn giao cả bản xem nhẹ và bản chi tiết nếu người dùng chọn, báo cáo danh sách chân chưa xác nhận, số đo độc lập và STEP khi có hình học CAD. Sai lệch round-trip của dữ liệu số không chứng minh kích thước bo ngoài đời.
