# 09 • Gói CAD, nhân vật nâng cao và video thành chuyển động

Các gói cài độc lập để máy yếu chỉ nạp khi dùng. Bản đầy đủ phải có bằng chứng chạy từng gói trên CPU. Phụ thuộc 06–07. Mỗi gói có mục kiểm tra tình trạng, phiên bản, đường dẫn do ứng dụng quản lý, lần thử gần nhất và cách khắc phục.

## 09.1 • CAD và PCB

1. Cách ly môi trường CadQuery/OpenCascade. Thử tạo, ghi và đọc lại solid có lỗ. Định nghĩa đơn vị, dung sai chia lưới, giới hạn số thực thể và thời gian chuyển đổi. Không chạy macro, script hoặc plugin từ tệp người dùng.
2. STEP. Đọc đơn vị và cấu trúc assembly. Giữ nguồn CAD bất biến, cây bộ phận và phép đặt, chuyển sang mesh xem trước theo dung sai. Nếu là shell hở, báo đúng loại. Khi xuất STEP phải dùng solid CAD còn hợp lệ, không đổi đuôi GLB.
3. DXF. Cho chọn lớp, khép đường bao line, polyline, arc, circle trong dung sai. Tô đỏ đoạn hở, đường trùng hoặc tự cắt. Loại chú thích khỏi đường đùn. Với đơn vị thiếu, yêu cầu xác nhận và nhập chiều dày. Hiện danh sách loại thực thể chưa hỗ trợ.
4. KiCad. Nhận board và tài nguyên 3D liên quan nằm trong phạm vi thư mục nhập an toàn. Kiểm tra phiên bản CLI hỗ trợ đích GLB hoặc STEP, đối chiếu số footprint, model thiếu, hướng và gốc. Không cho biến đường dẫn trỏ tùy ý ra ngoài. Chỉ tạo điểm nối từ pad đã ánh xạ và người dùng xác nhận.
5. Giữ liên kết giữa node CAD và mesh. Sau chỉnh mesh tự do, đánh dấu CAD cũ và chặn xuất STEP sai phiên bản. Muốn tiếp tục, người dùng có thể tái áp dụng thay đổi qua tham số CAD.

**Kiểm tra** với solid có lỗ, DXF hở một cạnh, DXF không đơn vị, PCB thiếu thư viện và PCB có đủ tài nguyên. Đo lại kích thước và vị trí lỗ ở GLB sau đổi mm sang m. Mở lại STEP trong trình đọc CAD.

## 09.2 • Blender và MPFB

- Dùng Blender nền với cấu hình sạch, vô hiệu thực thi script nhúng, chỉ chạy tác vụ do dự án kiểm soát. Khóa phiên bản plugin sau khi thử tạo mẫu, đổi tỷ lệ, rig và xuất vào GLB. Kiểm tra không cần màn hình hoặc GPU, tránh bước đòi viewport.
- Tách rig điều khiển cho tác giả và xương biến dạng cho game. Bake chuyển động ràng buộc thành keyframe khi cần. So sánh tư thế đầu, giữa và cuối trước và sau khi xuất. Không đưa xương điều khiển thừa vào profile game.
- Nếu MPFB không chạy ở chế độ nền, cho phép quy trình chuẩn bị trước mẫu có quyền, sau đó khớp, rig và xuất bằng công cụ CPU cục bộ. Ghi rõ giới hạn và không báo plugin hoạt động khi chưa đạt phép thử.

## 09.3 • Video thành animation

1. Nhập clip có quyền, kiểm tra độ dài, codec, độ phân giải, khung thời gian và hướng. Cho cắt đoạn và chọn người mục tiêu. Mặc định bỏ âm thanh. Dùng bộ giải mã CPU và thời điểm hiển thị thực để xử lý video tốc độ khung thay đổi.
2. Chạy bộ mốc pose CPU cục bộ, liên kết theo vị trí liên tục, cảnh báo khi nhiều người che nhau. Lưu mốc, thời gian và độ tin cậy. Không lưu định danh sinh trắc. Mốc tay và mặt là lựa chọn riêng.
3. Chuẩn hóa trái/phải, trục đứng, tỷ lệ và pose nghỉ. Lọc nhiễu theo thời gian, nội suy đoạn thiếu ngắn có đánh dấu. Đoạn dài phải cho sửa keyframe hoặc cắt, không tự bịa motion. Không coi độ sâu từ một camera là số đo chuẩn.
4. Từ hướng các xương và mặt phẳng khớp, tính quaternion cục bộ theo xương cha, giữ liên tục dấu và giới hạn xoắn. Dùng IK cho tay/chân nếu có mốc tiếp xúc. Khóa chân trong đoạn tiếp đất, làm mượt chuyển tiếp. Chọn chạy tại chỗ hoặc giữ chuyển động gốc.
5. So sánh video, stick figure và nhân vật tại cùng thời điểm. Cho kéo mốc, khóa tay thuận, đặt điểm cầm phụ kiện, xem vòng lặp và chọn frame rate xuất. Ghi clip vào GLB có skeleton tương thích, có thể xuất riêng kèm định danh rig.

**Nghiệm thu** với clip vẫy tay, bước đi, gập gối, đoạn mất cổ tay và video bị xoay. Không đổi tay, không trượt mốc thời gian quá một khung ở tốc độ xuất, khớp không đảo bất ngờ. So quãng trượt chân trước/sau hiệu chỉnh. Thử thiếu bộ giải mã và mô hình, UI phải nêu rõ cách cài gói offline và cho tạo keyframe tay.
