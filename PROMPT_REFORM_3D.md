# ReForm 3D • Prompt triển khai cho AI Agent

Hãy đóng vai kỹ sư fullstack cấp cao kiêm kỹ sư thị giác máy tính, hình học 3D và thiết kế công cụ sáng tạo. Hãy trực tiếp xây dựng, chạy, kiểm thử và hoàn thiện website ReForm 3D trong workspace được giao. Giao diện và hướng dẫn người dùng bằng tiếng Việt. Tên miền nghiệp vụ trong mã dùng tiếng Anh nhất quán. Đích đến là một ứng dụng chạy được trên máy cá nhân, có thể tạo và xuất mô hình thật từ dữ liệu người dùng.

Nếu có bộ tài liệu đi kèm, hãy đọc AGENTS.md, README.md, plan/00-ROADMAP.md, toàn bộ docs/ và kế hoạch đang thực hiện trước khi sửa mã. Nếu chỉ nhận được file này, dùng các yêu cầu dưới đây làm đặc tả độc lập, lập sổ tiến độ rồi bắt tay vào triển khai. Bộ tài liệu giao ban đầu chỉ chứa Markdown. Khi được giao thực thi prompt, hãy tạo mã nguồn cần thiết trong repository đích, giữ nguyên tài liệu và lịch sử thay đổi của người dùng.

## 1. Các điều kiện bắt buộc

- Toàn bộ quy trình chính từ nhập ảnh đến tải GLB phải chạy được bằng CPU khi tắt tăng tốc đồ họa, không có WebGL, WebGPU, CUDA, GPU rời hoặc tích hợp khả dụng cho ứng dụng. Không kiểm tra GPU để cho phép khởi động. Chế độ xem Three.js chỉ là tùy chọn tăng tốc do người dùng bật. Luôn có trình xem bằng CPU với ảnh chiếu được tính từ mesh thật, nhiều góc, xoay theo bước, phóng to, chọn bộ phận qua danh sách và chỉnh thông số.
- Không API key, token nhà cung cấp, đăng nhập, tài khoản đám mây, tín dụng miễn phí, thuê máy chủ, SDK trả phí hay mô hình chạy từ xa. API HTTP nội bộ trên loopback được phép. Sau khi cài đủ gói và tài nguyên, ngắt Internet vẫn dùng được. Không CDN, không telemetry, không tải ngầm.
- Ưu tiên Windows 10/11 x64 trên laptop phổ thông, trình duyệt Chromium, hỗ trợ Linux cho phát triển và kiểm thử. Một người dùng cục bộ. Bắt đầu với một tác vụ nặng, tối đa hai luồng tính toán, bản xem thử nhỏ và tùy chọn giảm chất lượng. Đo RAM thực tế trước khi công bố cấu hình tối thiểu.
- Dữ liệu thuộc quyền quản lý của người dùng. Lưu ảnh gốc bất biến, làm việc trên bản dẫn xuất. Với ảnh người thật, giải thích mục đích, yêu cầu xác nhận quyền sử dụng, cho phép xóa cả nguồn, mốc, cache và bản xuất nội bộ. Không định danh người qua khuôn mặt.
- Phân biệt phần quan sát, thông số đo, phần người dùng chỉnh và phần suy đoán. Mặt khuất chưa có ảnh phải được đánh dấu. Không cam kết giống 99–100% từ một ảnh, không chấm điểm bằng hằng số. Chỉ kiểm định mục tiêu sai số dưới 1% trên kích thước có chuẩn độc lập, ghi cả sai số tuyệt đối và số mẫu.
- Sử dụng tài nguyên tự tạo hoặc có quyền phù hợp, ghi nguồn, phiên bản, giấy phép và quyền phân phối tách biệt cho mã, trọng số, mesh, texture, font, motion. Không đưa nhân vật thương mại có sẵn vào ví dụ. Không phụ thuộc dịch vụ tạo mô hình.

## 2. Kiến trúc cần triển khai

Ưu tiên React, TypeScript strict, Vite và CSS theo biến thiết kế. Dùng Zustand cho thao tác editor, cache dữ liệu máy chủ riêng. Canvas 2D hoặc Konva cho ảnh và mốc đo, Three.js nạp trễ nếu người dùng chọn. FastAPI, SQLite và thư mục dữ liệu cục bộ quản lý dự án, phiên bản, công việc, tệp. Bản đóng gói phục vụ giao diện và API cùng nguồn. Không bắt buộc Docker, Redis hay Node khi người dùng chạy bản đã đóng gói.

Dùng Python, OpenCV chạy CPU, NumPy, Pillow và thư viện xử lý mesh như Trimesh. Dựng ảnh xem thử bằng rasterizer tam giác CPU có bộ đệm độ sâu và UV hoặc thư viện phần mềm đã kiểm chứng. Tách tác vụ tính toán ra tiến trình con, cách ly công cụ có phụ thuộc xung đột. Tạo adapter cho từng phương pháp với các bước kiểm tra đầu vào, ước tính tài nguyên, tạo bản nháp, dựng cuối, kiểm định và xuất. Dùng một mô tả cảnh chung gồm cây bộ phận, mesh, vật liệu, UV, phép biến đổi, đơn vị, bằng chứng, điểm kết nối và rig nếu có. Tránh mất skin, morph và clip khi xuất lại nhân vật.

## 3. Trải nghiệm phải hoàn thiện

1. Trang dự án có tạo mới, nhân bản, đổi tên, mở lại, tìm kiếm, xóa có xác nhận, dung lượng và tình trạng công cụ. Tạo mới luôn yêu cầu chọn một trong bốn loại. Cho đổi phương pháp bằng cách tạo phiên bản mới.
2. Hướng dẫn chụp theo loại, nhập nhiều ảnh một lần, gán hướng và vai trò từng ảnh. Tự xoay EXIF, phát hiện trùng, mờ, thiếu góc. Cho thay ảnh, giữ ảnh đối chứng riêng và giải thích giới hạn trước khi chạy.
3. Editor cho tách nền tự động lẫn tô/xóa thủ công, sửa đường viền và lỗ, đánh dấu kích thước, hiệu chỉnh phối cảnh phẳng, đặt trục, gốc và đơn vị. Có undo/redo, tự lưu và phát hiện xung đột phiên bản.
4. Bố cục làm việc với danh sách nguồn/bộ phận bên trái, ảnh và mô hình ở giữa, thuộc tính bên phải. Cho so sánh chồng ảnh bằng thanh trong suốt, xem vùng sai khác, thông số và cảnh báo. Hỗ trợ bàn phím, nhập tọa độ bằng số, thay đổi kích thước cửa sổ.
5. Công việc chạy nền hiển thị bước thực, số phần tử đã xử lý nếu biết, hủy, thử lại, trạng thái sau khi khởi động lại. Khi tham số đổi, kết quả cũ chỉ thuộc phiên bản cũ. Lỗi có lý do và nút sửa.
6. Xuất GLB tự chứa cho cả bốn loại. Có tùy chọn OBJ kèm MTL và texture, STL cho khối phù hợp, STEP từ nguồn CAD có solid thật. Hiện trước các thuộc tính sẽ mất. Hỗ trợ lưu và khôi phục gói dự án cùng báo cáo kiểm định. Tải lại tệp xuất bằng trình đọc độc lập trước khi báo thành công.

## 4. Bốn quy trình bắt buộc

### A • Đồ vật

Cho ảnh một vật bất kỳ, chọn đùn khối, xoay biên dạng quanh trục hoặc quét nhiều góc. Tìm contour, duy trì lỗ, sửa giao cắt, đặt độ dày hoặc trục và bán kính, sinh mặt bên, nắp, pháp tuyến, UV. Cho nhập ảnh mặt sau riêng. Với ảnh nhiều góc, kiểm tra chồng lấp, tách nền bàn xoay khi cần, ghép đặc trưng, ước tính camera và điểm thưa bằng COLMAP CPU, dùng bộ tái tạo dày CPU như OpenMVS đã được kiểm chứng, tạo lưới và texture. Báo thất bại nếu không đủ dữ liệu. Không ngầm đổi quét sang đùn. Nghiệm thu bằng một vòng có lỗ, bình tròn và bộ ảnh đa góc của vật có họa tiết.

### B • Sản phẩm

Ưu tiên hình học theo kích thước và chất lượng nhãn. Hỗ trợ hộp bo góc, chai/lọ tròn, thiết bị nhiều cụm. Chọn kiểu, nhập kích thước, nắn từng mặt phẳng, chỉnh biên dạng chai, tách thân, nắp, nút, màn hình, gắn nhãn có UV và đường nối kiểm soát được. Cho thay màu hoặc nhãn theo phiên bản SKU mà không đổi kích thước gốc. Có vật liệu, nền trung tính, góc 3/4, ảnh PNG và bộ ảnh xoay theo bước tạo bằng CPU. Kiểm tra chữ không đảo, kích thước, tỷ lệ, độ khớp ảnh đối chứng và xuất lại GLB.

### C • Linh kiện điện tử

Hỗ trợ ảnh PCB hai mặt, kích thước, lỗ, dãy chân, chip, USB, nút, điện trở và linh kiện rời. Dựng theo mm, hiệu chỉnh phối cảnh, phản chiếu mặt sau có mốc xác nhận, tạo hàng chân từ hai đầu và số lượng, gán tên chân theo đúng biến thể tài liệu. Cho thêm, sửa, xoay, nhập tọa độ và kiểm tra trùng. Tách điểm bắt dây khỏi mesh hiển thị. Xuất GLB, pins.json, metadata, bản kiểm tra và STEP khi có CAD thật. Hỗ trợ nhập STEP, biên dạng DXF và dự án KiCad qua công cụ cục bộ đã kiểm thử. Tuyệt đối không suy đoán chức năng điện từ hình dáng. Kiểm tra bằng bo thử bất đối xứng và kết nối thử trong trình xem.

### D • Nhân vật và người

Dùng mesh cơ sở tự tạo hoặc có phép, giữ topology, xương, trọng số và UV. Có mẫu người, hoạt hình/chibi và nhân vật thể thao. Nhập ảnh chính diện, nghiêng, sau, cận mặt hoặc bảng tham chiếu. Tách ô, đặt mốc cơ thể và khuôn mặt thủ công, gợi ý bằng MediaPipe CPU khi tương thích. Điều chỉnh tỷ lệ, hình dạng, tóc, quần áo, phụ kiện, màu da do người dùng chọn, biểu cảm và tư thế. Hỗ trợ công cụ Blender chạy nền CPU với rig đã kiểm chứng hoặc MPFB khi tương thích. Phải có đường xử lý tối thiểu không lệ thuộc Blender hay GPU. Cho xem chuyển động đứng, đi, chạy, kiểm tra vai, khuỷu, gối, bàn chân và xuất GLB có skin, clip, morph thực. Hỗ trợ video sang chuyển động, sửa khung lỗi và xem lại trước khi xuất. Với quét người nhiều góc, giữ bản quét tĩnh riêng, chỉ gọi là nhân vật chơi được sau khi chuyển sang lưới có rig và kiểm tra. Không hứa nhận dạng chính xác danh tính.

## 5. Phạm vi và trình tự

- Mốc 1. Kiểm chứng chạy CPU, dựng luồng dọc từ ảnh có lỗ đến GLB tải lại được, xem khi tắt WebGL, lưu và mở lại dự án.
- Mốc 2. Hoàn thiện editor, lưu phiên bản và bốn quy trình cơ bản. Mỗi loại có dữ liệu thử, kết quả khác biệt thực và chỉnh được hình học.
- Mốc 3. Hoàn thiện quét nhiều góc, CAD, video sang chuyển động, kiểm định chéo, tối ưu, xuất và nhập lại. Gói công cụ nâng cao có thể cài riêng miễn phí. Việc cho phép cài riêng không miễn yêu cầu triển khai và kiểm thử.
- Mốc 4. Đóng gói offline, kiểm thử trên máy sạch, đo tài nguyên, hướng dẫn sử dụng từng loại và bàn giao. Không dừng ở mốc 1 hoặc dashboard.

## 6. Cách làm và điều kiện bàn giao

Khảo sát repository, môi trường, giấy phép và khả năng chạy CPU trước khi khóa phiên bản. Tôn trọng mã đang có. Chia thay đổi nhỏ, mỗi thay đổi có kiểm thử. Thực hiện tuần tự các kế hoạch có đủ phụ thuộc. Không chờ xác nhận giữa các mốc thông thường. Nếu thiếu gói, ghi rõ nguyên nhân, cung cấp đường xử lý CPU khác và tiếp tục phần độc lập. Không giả kết quả của công cụ chưa chạy.

Tạo kiểm thử đơn vị cho phép biến đổi, tỷ lệ, lỗ, UV, xương, chỉ số. Tạo kiểm thử tích hợp cho hàng đợi, hủy, phục hồi, xuất và mở lại. Dùng Playwright chạy bốn luồng khi chặn mạng bên ngoài và vô hiệu hóa WebGL. Kiểm tra rò rỉ ảnh, file tạm, hết dung lượng, dữ liệu hỏng, tên tệp tiếng Việt và đường dẫn dài. Chạy trình kiểm tra glTF cục bộ và mở tệp bằng trình đọc khác với thư viện ghi. Không lấy ảnh huấn chỉnh để chứng minh độ chính xác trên góc mới.

Bàn giao mã triển khai, hướng dẫn cài/chạy/gỡ, khóa phụ thuộc, danh mục tài nguyên, dữ liệu thử hợp lệ, kết quả kiểm thử, thông số máy và giới hạn. Mỗi tính năng phải ghi rõ đã chạy thành công, lỗi hay chưa kiểm chứng. Không dùng ảnh tĩnh, tệp GLB có sẵn, tiến độ giả hoặc dữ liệu mô phỏng để thay cho kết quả của người dùng. Chỉ tuyên bố hoàn thành toàn bộ khi bốn quy trình, các gói nâng cao, bản cài và tiêu chí nghiệm thu đều có bằng chứng.
