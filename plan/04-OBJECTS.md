# 04 • Đồ vật từ đường viền, biên dạng và ảnh nhiều góc

**Mục đích** là tái tạo hình dạng của vật có thật như vòng đệm, móc khóa, bình hoặc tượng. Chọn Sản phẩm nếu người dùng cần thay nhãn, phân cụm chi tiết và quản lý SKU. Phụ thuộc 03. Phần quét đa góc nghiệm thu cùng [08](08-MULTIVIEW.md).

## 04.1 • Chọn đường dựng

| Dữ liệu | Hướng đề xuất | Cần xác nhận |
|---|---|---|
| Ảnh chính diện vật phẳng, logo có lỗ | Đùn contour | Độ dày, mặt sau, bán kính bo |
| Ảnh ngang vật gần tròn xoay | Xoay biên dạng | Trục, đường kính, đáy, rỗng hay đặc |
| Ảnh trước và bên, vật không tròn | Dựng cụm khối thủ công theo hai ảnh | Cùng tỷ lệ, chiều sâu, phần bị che |
| Nhiều ảnh liên tục có thị sai | Quét đa góc | Điều kiện ánh sáng và thước chuẩn |

Hiển thị bản giải thích trước khi chạy. Với cốc có quai, chỉ xoay phần thân, cho vẽ quai bằng đường tâm và tiết diện, ghép thành cụm. Không nhân quai thành vành quanh bình.

## 04.2 • Đùn vật phẳng

1. Đọc mask đã duyệt. Gắn nhãn vùng liên thông, cho chọn giữ nhiều vùng rời. Phân cấp vòng ngoài, lỗ và đảo nằm trong lỗ theo độ sâu chứa nhau. Không tự lấp lỗ nhỏ chỉ vì diện tích.
2. Chuyển về tọa độ vật thể, chuẩn hóa chiều đi vòng. Đơn giản hóa theo mức sai lệch người dùng cho phép, giữ các góc và lỗ. Phát hiện cạnh cắt, đỉnh trùng, đoạn quá ngắn. Tô đỏ vị trí cần sửa, cho kéo hoặc nhập tọa độ.
3. Tam giác hóa có ràng buộc cho nắp trước và sau, nối từng vòng sang mặt đối diện, đảo chiều pháp tuyến thành lỗ. Giới hạn bo nhỏ hơn độ dày khả dụng và khoảng trống cục bộ. Nếu thất bại, giữ bản sắc cạnh và báo giá trị cần điều chỉnh.
4. Tạo UV mặt trước từ tọa độ ảnh đã nắn, UV mặt sau từ ảnh đã căn có dấu định hướng. Trải mặt bên theo độ dài cung tích lũy. Cạnh không có ảnh nhận màu do người dùng chọn và nhãn ước lượng.
5. Kiểm tra khối kín sau khi hợp nhất đỉnh hình học trùng vị trí phục vụ kiểm tra, tránh nhầm seam UV với vết nứt. Không sửa hỏng UV của mesh xuất.

## 04.3 • Xoay biên dạng và cụm khối

- Chọn hai điểm làm trục, vẽ đường bán kính theo chiều cao. So sánh biên hai bên để cảnh báo bất đối xứng. Cho chọn cạnh chuẩn, sửa từng nút và khóa bán kính ở cao độ cụ thể.
- Tạo vòng theo sai số dây cung, giảm phân đoạn cho preview, đóng đường nối 360°, xử lý điểm có bán kính bằng 0 không sinh tam giác suy biến. Với bình hở, tạo biên trong, đáy, vành và kiểm tra thành không xuyên nhau.
- Với đồ vật nhiều cụm, cho đặt hộp, gần trụ, cầu hoặc đường quét có tên riêng. Lưu kích thước và biến đổi từng phần. Chế độ gộp hiển thị không đồng nghĩa hợp khối in 3D. Chỉ cho xuất dạng khối kín khi kiểm tra đạt.

## 04.4 • Ca nghiệm thu

| ID | Thao tác | Điều phải quan sát |
|---|---|---|
| O1 | Vòng 40 mm, lỗ lệch tâm, đổi dày từ 3 sang 6 mm | Lỗ thông, tâm lỗ không trôi, bề dày gấp đôi |
| O2 | Logo hai đảo và một lỗ, cố kéo giao cắt | Giữ đúng số vùng, lỗi chỉ đúng cạnh, undo khôi phục |
| O3 | Bình hở đường kính 60 mm, thêm quai lệch | Có đáy và lòng, không nhân bản quai, không nứt seam |
| O4 | Một ảnh tượng nhìn thẳng | Cảnh báo thiếu chiều sâu, không báo đã quét 360° |
| O5 | Nhiều ảnh vật có họa tiết | Chạy thật nhánh 08 và đánh giá ảnh giữ lại |

**Đầu ra** gồm GLB, công thức dựng có thể chỉnh lại, ảnh CPU và báo cáo phần chưa nhìn thấy. Cho tải STL khi khối đạt chuẩn. Trường hợp thiếu mặt sau không được gán ảnh trước thành mặt sau đã xác minh.
