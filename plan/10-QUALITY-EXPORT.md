# 10 • Kiểm định độ chính xác và xuất tệp

**Phụ thuộc cuối** 04–09. Dùng chung cơ chế kiểm định từ M1. Mục tiêu là nói rõ điều gì đã được kiểm chứng, bằng dữ liệu nào, trên phiên bản nào.

## 10.1 • Tập đối chứng

- Trước khi dựng, đánh dấu ảnh và số đo dùng để khớp, kiểm tra hoặc chưa phân vai. Ảnh đối chứng không tham gia tối ưu, UV và chọn mô hình. Nếu người dùng sửa kết quả dựa vào ảnh đó, đổi nhãn thành tham chiếu và ghi cần đối chứng mới.
- Lưu đơn vị, nguồn đo, độ phân giải dụng cụ, sai số cho phép và camera. Ảnh chụp khác tiêu cự, tư thế hoặc sai phối cảnh không so trực tiếp. Căn camera bằng mốc riêng, không biến dạng mô hình để tối đa hóa điểm kiểm tra.
- So sánh kết quả đọc lại từ file đã xuất, không chỉ dữ liệu trước tối ưu. Tách sai số so với vật thật, sai số khi chuyển định dạng và độ khớp ảnh.

## 10.2 • Chỉ số cần tính

| Chỉ số | Cách tính | Khi không dùng |
|---|---|---|
| Kích thước | Trị tuyệt đối của chênh lệch mm, phần trăm bằng chênh tuyệt đối chia trị tuyệt đối chuẩn nhân 100 | Chuẩn 0 chỉ báo mm, thiếu chuẩn ghi chưa đo |
| IoU silhouette | Số pixel giao chia số pixel hợp của hai mask đã căn | Hai mask đều trống hoặc sai camera |
| Biên | Khoảng cách điểm biên gần nhất hai chiều, báo trung vị và P95 theo pixel | Không suy ra mm cho chiều sâu chưa biết |
| Mốc | Khoảng cách Euclid theo cùng gốc, cùng đơn vị, báo trung bình và lớn nhất | Không ghép mốc chỉ theo tên hiển thị trùng |
| Texture | SSIM tùy chọn trên ảnh cùng tỷ lệ, màu và điều kiện sáng, chỉ vùng có dữ liệu | Không đại diện cho độ chính xác hình học |
| Cấu trúc | Đếm lỗ, bộ phận, chân, skin, clip, morph và tài nguyên thiếu | Không gộp thành một tỷ lệ giống chung |
| Chuyển động | Độ trượt chân khi tiếp đất, số khung mất mốc, độ lệch thời gian, kiểm tra xuyên mesh | Thiếu nhãn tiếp đất ghi chưa kiểm chứng |

Ví dụ số học độc lập. Chuẩn 50 mm đo lại 49,7 mm có sai số 0,3 mm, tức 0,6%. Chuẩn 2 mm đo lại 2,1 mm sai 0,1 mm, tức 5%. Không lấy trung bình để kết luận mọi kích thước đạt. Nếu tiêu chí là dưới 1%, giá trị đúng 1% chưa đạt. Hiển thị số lượng đạt trên tổng số chuẩn hợp lệ và số chưa đo. Khi độ bất định dụng cụ lớn hơn dung sai, thông báo chưa đủ độ phân giải để kết luận.

## 10.3 • Xuất và xác thực

1. Cho chọn phiên bản, mục đích web, game, in hoặc CAD. Hiện thuộc tính bị mất, ước tính dung lượng và lựa chọn có đưa nguồn riêng tư vào gói dự án hay không. Mặc định GLB không kèm ảnh nguồn, trừ texture người dùng đã duyệt. Cảnh báo texture có thể chứa mặt người hoặc thông tin in trên sản phẩm.
2. Kiểm tra tọa độ hữu hạn, chỉ số đỉnh, hướng, phần tử suy biến, UV, tài nguyên, transform, bind matrices, thời gian clip, điểm kết nối. Kiểm tra kín cho in, không ép tóc hoặc vải một mặt thành khối. Khi lỗi, liên kết tới bộ phận và giữ bản đã xuất tốt trước đó.
3. Xuất GLB chuẩn tự chứa trước, không nén bắt buộc. OBJ đóng kèm MTL và ảnh đúng đường dẫn tương đối. STL khai báo đơn vị trong tài liệu đi kèm. STEP chỉ từ solid. Với gói điện tử, giữ tên node và manifest ánh xạ chân. Với nhân vật, giữ morph, xương và hoạt ảnh.
4. LOD, KTX2 hoặc nén mesh là tùy chọn. Dùng công cụ CPU, kiểm lại bằng bộ giải mã tương ứng. Không gộp hai phần có socket khác nhau, không loại điểm kết nối, không giảm đỉnh làm sai morph. Cho trở về GLB chuẩn nếu nơi tiêu thụ không hỗ trợ.
5. Chạy glTF Validator cục bộ và trình đọc khác với bộ ghi. So sánh bounding box, dấu hướng, texture, UID, thời lượng clip và vị trí đỉnh mẫu ở các pose. Mở lại gói dự án trong thư mục mới khi không có cache. Ghi báo cáo theo phiên bản và công bố tệp sau khi đạt.

## Nghiệm thu

Cố tình lật UV, bỏ tài nguyên texture, đổi sai mm/m, bỏ clip và thay UID. Từng ca phải bị phát hiện đúng cấp độ, không xuất thành công âm thầm. Thiếu chuẩn không được biến thành điểm 0 hay 100. Bản nháp hợp lệ hình học nhưng thiếu tham chiếu được phép tải kèm nhãn chưa xác minh.
