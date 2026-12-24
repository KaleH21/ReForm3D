# 07 • Nhân vật game, avatar và người thật

**Mục tiêu** là avatar chỉnh được, có thể đưa vào game. Tách độ giống, chất lượng biến dạng và hiệu năng. Một bản quét tĩnh đẹp không đáp ứng yêu cầu nhân vật có rig. Phụ thuộc 03. Hoàn thiện quét và chuyển động tại [08](08-MULTIVIEW.md) và [09](09-EXTENSIONS.md).

## 07.1 • Tài nguyên cơ sở

- Chuẩn bị mẫu người tỷ lệ tự nhiên, hoạt hình/chibi và vận động viên nguyên bản. Có thể dùng cùng topology với các biến thể tỷ lệ nếu kiểm tra khớp từng mẫu. Hồ sơ mỗi mẫu ghi nguồn, quyền chỉnh sửa, quyền xuất thương mại nếu có, đơn vị, hướng nhìn, pose nghỉ, số đỉnh, UV, danh sách xương, socket và biến dạng hỗ trợ.
- Tạo ít nhất một rig thủ tục đơn giản thuộc dự án có skin, khuỷu, gối, cổ tay, bàn chân, đầu và thân để chạy khi không có Blender. Giữ dữ liệu rig ở định dạng trung gian có thể đọc bằng CPU. Tách lớp nạp, biến đổi và xuất. Mẫu chibi cần giới hạn khác người thật.
- Có bộ tóc ngắn/dài, áo, quần, giày, kính hoặc vật cầm mẫu do dự án tự tạo hoặc có quyền. Tách bộ phận cứng gắn socket khỏi quần áo cần skin. Kiểm tra phiên bản rig tương thích trước khi thay đồ.

## 07.2 • Nhập tham chiếu và điều chỉnh

1. Cho chọn nhân vật minh họa, avatar người thật hoặc mẫu có sẵn. Với ảnh/video người thật, xác nhận quyền và giải thích lưu cục bộ trước khi xử lý. Dùng ảnh người trưởng thành có đồng ý hoặc mẫu tổng hợp để kiểm thử.
2. Nhận ảnh trước, nghiêng, sau, cận mặt, trang phục, sheet nhiều ô và tư thế A/T. Cho cắt ô, đánh dấu trái/phải theo nhân vật, đường đất, đỉnh đầu, chiều cao, hướng camera. Xử lý khác tư thế bằng phép đặt pose riêng cho từng ảnh. Không ép nhiều hướng mâu thuẫn thành một dáng.
3. Gợi ý mốc bằng mô hình cơ thể chạy CPU khi có gói motion. Với điểm thiếu hoặc độ tin cậy thấp, hiển thị nét đứt và cho gắn tay. Có lựa chọn bỏ qua mốc bị che. Lưu nguồn, độ tin cậy và cờ người dùng khóa. Không dùng chỉ số tin cậy để khẳng định danh tính hoặc số đo thật.
4. Khớp thô vị trí, tỷ lệ và góc nhìn trước. Sau đó chỉnh tỷ lệ đầu/thân, vai, hông, đoạn tay chân và đường viền. Tối ưu sai lệch hình chiếu mốc có trọng số và silhouette trên ảnh dựng với giới hạn hợp lý cho từng mẫu. Giữ chiều dài xương nhất quán qua các pose. Người dùng có thể khóa tham số và trả về bản gốc.
5. Điều chỉnh mặt bằng morph có sẵn cho hàm, mắt, mũi và miệng. Cho chọn màu, tóc, trang phục thủ công. Chiếu texture từ vùng nhìn được, tránh bóng đổ và phần mắt đã có mesh riêng. Gắn nhãn vùng tóc, sau đầu và lưng ước lượng. Không suy luận thuộc tính nhạy cảm.
6. Tạo bảng so ảnh trước/xiên và kết quả, hiển thị vị trí khớp, vùng sai khác, chiều cao và phần chưa kiểm chứng. Lưu recipe gồm mẫu, mốc, camera, tham số, chỉnh tay và thứ tự thay đồ.

## 07.3 • Rig, skin và biểu cảm

- Chuẩn hóa ánh xạ xương root, hips, spine, neck, head, clavicle, upper/lower arm, hand, upper/lower leg, foot hai bên. Tách dịch chuyển root khỏi chuyển động cục bộ. Sau đổi tỷ lệ ở pose nghỉ, tính lại bind pose và inverse bind matrices tương thích.
- Trọng số hữu hạn, không âm, tối đa bốn ảnh hưởng mỗi đỉnh theo profile game, tổng gần 1. Với đỉnh chưa có xương, báo vùng lỗi và cho sửa. Áo quần được chuyển trọng số từ thân gần nhất có ràng buộc vùng để tránh áo dính tay đối diện.
- Tạo điều khiển nhắm mắt, cười và mở miệng. Kiểm tra bảo toàn thứ tự đỉnh cho morph. Tính morph trước skin khi dựng hình CPU. Ẩn lớp cơ thể dưới quần áo theo mặt nạ có thể phục hồi, không xóa vĩnh viễn.
- Với bản quét người, giữ nguyên scan tĩnh, căn mốc và fit mẫu đã rig, chiếu lại chi tiết và kiểm tra xuyên bề mặt. Nếu fit không đạt, cho sửa hoặc chỉ xuất scan tĩnh kèm cảnh báo.

## 07.4 • Chuyển động và game

Cung cấp clip nguyên bản đứng, đi, chạy và kiểm tra gập khớp. Có play, pause, kéo thời gian, tốc độ, lặp, tùy chọn root motion hoặc chạy tại chỗ. Chế độ CPU vẽ khung theo yêu cầu và có thể cache chuỗi ảnh thu nhỏ. Thêm preset thể thao có vị trí gắn vợt ở tay thuận và thao tác giơ tay/đánh thử. Có thể bổ sung clip ngoài có quyền qua nhánh 09.

Cho xem số tam giác, vật liệu, xương và dung lượng texture. Thử ngân sách 15–40 nghìn tam giác cho mẫu game thông thường và thấp hơn cho LOD xa, không tự giảm lưới nếu sẽ phá morph. Kiểm tra bằng trình đọc skin độc lập, không chỉ xem ảnh preview của chính ứng dụng.

## 07.5 • Nghiệm thu

- C1. Tắt Blender, gói motion và WebGL. Đặt mốc bằng tay, thay tỷ lệ đầu và tay, mở lại dự án. Đo chiều dài đoạn tay thay đổi và bàn tay vẫn bám xương.
- C2. Nhập sheet chibi có đầu lớn và mốc nhận sai. Sửa tay, khóa đầu, chạy khớp lại. Tỷ lệ đã khóa không đổi.
- C3. Gập khuỷu 90°, nâng vai, gập gối, ngồi thấp. So clip qua ít nhất đầu, giữa và cuối. Không đứt chi, đảo tay trái/phải hoặc kéo vùng thân bất thường. Đánh giá thủ công xuyên áo và tiếp xúc chân.
- C4. Đọc GLB ở trình xem độc lập, xác minh skin, pose nghỉ, ba clip và morph khác 0 làm thay đổi tọa độ đỉnh. Vợt đi theo tay. Tên xương và clip không trùng mơ hồ.
- C5. Thử ảnh một góc. Hệ thống đánh dấu lưng chưa xác minh. Xóa dự án thử và kiểm tra thumbnail, mốc khuôn mặt, video, cache pose, bản dựng và tệp tạm thuộc dự án đã được dọn.
