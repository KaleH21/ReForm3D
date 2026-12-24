# ReForm 3D · Hướng dẫn thiết kế UI/UX

**Dành cho AI Agent triển khai frontend.** Đọc trước khi thiết kế màn hình đầu tiên. Tài liệu này quy định phong cách, bố cục, trạng thái và cách kiểm tra giao diện. Trong bộ ReForm 3D, dùng cùng 03-UX.md về luồng thao tác, 02-CONTRACTS.md về dữ liệu và plan/03-STUDIO.md về trình chỉnh sửa. Các kích thước dưới đây tính theo CSS pixel. Số đo và tên dự án trong ví dụ là dữ liệu thử.

## 1. Phong cách chủ đạo

Thiết kế ReForm 3D như một **bàn làm việc kỹ thuật số sáng, gọn và chính xác**. Khi mở dự án, người dùng phải nhận ra ngay vật đang dựng, bộ phận đang chọn và hành động tiếp theo. Khi chỉnh thông số, vật thể vẫn nằm trong tầm nhìn.

- Nền xám lạnh rất nhạt, hai bảng công cụ trắng, chữ xanh than, teal đậm cho hành động chính. Để chính màu sắc và chất liệu của mô hình thu hút mắt.
- Dấu hiệu nhận diện là bốn góc căn ảnh mảnh ở vùng xem cùng nhãn góc nhìn và thước tỷ lệ khi có chuẩn. Ẩn các dấu này lúc xuất ảnh. Khi camera phối cảnh không có mặt phẳng chuẩn, ẩn thước.
- Viết tên **ReForm 3D** bằng chữ đậm vừa. Có thể dùng teal cho “3D”. Không cần biểu tượng trang trí cạnh tên từng khu vực.
- Phân cấp bằng kích thước chữ, khoảng cách và đường chia. Tránh bọc từng nhóm nhỏ trong thẻ nổi, đổ bóng dày, gradient tím, hiệu ứng kính, lưới chấm quá đậm hoặc màn hình chào chiếm hết chiều cao.
- Ưu tiên nhãn chữ tiếng Việt. Chỉ dùng biểu tượng thao tác quen thuộc khi tiết kiệm diện tích, kèm tên truy cập và chú thích khi rê hoặc lấy nét. Nút tạo, dựng, kiểm tra, xuất và xóa luôn có chữ.

## 2. Màu và độ tương phản

Khai báo các màu dưới dạng biến dùng chung. Component gọi tên theo vai trò. Không rải mã màu trực tiếp trong từng màn hình.

| Vai trò | Màu | Cách dùng |
|---|---|---|
| surface.app | #F5F7F8 | Nền thư viện và trang thiết lập |
| surface.panel | #FFFFFF | Thanh công cụ, form, bảng, hộp thoại |
| surface.stage | #E9EFF1 | Nền trung tính cho mô hình |
| text.primary | #12272E | Tiêu đề, số đo, nội dung quan trọng |
| text.secondary | #475D65 | Nhãn, chú thích, thông tin phụ |
| line.subtle | #DCE5E7 | Đường phân nhóm trang trí |
| line.control | #75888F | Viền trường nhập khi cần nhận diện trên nền sáng |
| action.primary | #006D64 | Nút chính với chữ trắng và liên kết trên nền trắng |
| action.hover | #005B54 | Nút chính khi rê chuột |
| action.pressed | #004B46 | Nút khi nhấn |
| selection.fill | #E0F4F0 | Nền hàng đang chọn, kết hợp vạch teal và chữ đậm |
| focus.ring | #006D64 | Viền lấy nét 2 px, cách thành phần 2 px |
| status.success | #17613C trên #E8F6ED | Đã lưu, đã kiểm tra |
| status.warning | #854700 trên #FFF3D9 | Thiếu ảnh, chưa có chuẩn, vùng ước lượng |
| status.error | #AA2433 trên #FFF0F1 | Không thể xử lý, dữ liệu sai, thao tác xóa |

**Quy tắc kiểm tra.** Đặt mục tiêu tương phản ít nhất 4,5:1 cho chữ thường và 3:1 cho điều khiển quan trọng với nền kề. Viền nhạt chỉ phân tách trang trí. Với ảnh hoặc mesh có màu trùng với teal, dùng đường chọn hai lớp trắng và xanh than, thêm số hiệu điểm. Khi bật bản đồ sai khác, có chú giải giá trị và kiểu gạch chéo cho vùng chưa quan sát.

Màu bề mặt ứng dụng không được làm đổi màu texture, ảnh xuất hoặc thông số vật liệu. Cho đổi riêng nền vùng xem sang trắng, xám than hoặc ô caro khi cần kiểm tra vật sáng, vật tối hoặc độ trong suốt.

## 3. Chữ, khoảng cách và hình khối

Ưu tiên Segoe UI trên Windows, sau đó system-ui và sans-serif. Nếu chọn font riêng, đóng gói cục bộ với đủ dấu tiếng Việt và quyền sử dụng. Không gọi Google Fonts hoặc CDN. Dùng chữ số có độ rộng cố định cho bảng đo và thời gian.

| Thành phần | Cỡ / chiều cao dòng | Độ đậm |
|---|---|---|
| Tiêu đề trang | 24 / 32 | 650 hoặc 600 |
| Tiêu đề hộp thoại | 20 / 28 | 600 |
| Tên dự án trên thanh trên | 16 / 24 | 600 |
| Nhóm thuộc tính | 14 / 20 | 600 |
| Nội dung, trường nhập, nút | 14 / 20 | 400–600 |
| Nhãn và hàng dữ liệu dày | 13 / 20 | 400–500 |
| Chú thích ngắn, đơn vị | 12 / 18 | 400–500 |

- Dùng bước 4 px. Khoảng cách nhãn đến trường 4 px, hai điều khiển liên quan 8 px, hai hàng 12 px, lề bảng 16 px, hai nhóm 20–24 px. Duy trì cùng đường căn trái.
- Nút và trường nhập cao 36 px trên desktop, thao tác dày tối thiểu 32 px khi có chuột. Vùng chạm trên thiết bị cảm ứng tối thiểu 44 × 44 px. Nút chính rộng theo nội dung.
- Bo góc 6 px cho điều khiển, 10 px cho thẻ dự án, 12 px cho hộp thoại. Chỉ đổ bóng nhẹ cho menu hoặc lớp nổi cần tách khỏi canvas. Không bo tròn cả panel cố định.
- Viết “Dựng mô hình”, “Thêm ảnh”, “Xuất GLB”. Tránh viết hoa toàn bộ, chữ quá dài trong nút và nhãn mơ hồ như “OK”. Giữ dấu tiếng Việt khi viết hoa.
- Đặt nhãn ngay trên giá trị. Với nhóm kích thước, xếp Rộng, Cao, Sâu cùng hàng khi đủ chỗ. Đơn vị nằm sát ô nhập. Không kéo nhãn và giá trị về hai mép bảng tạo khoảng trắng lớn.

## 4. Thư viện dự án và luồng tạo mới

### Thư viện

Thanh đầu hiển thị tên ứng dụng, Dự án, Tác vụ và Cài đặt. Bên dưới là tiêu đề “Dự án của tôi”, ô tìm kiếm, bộ lọc loại, nút chuyển lưới/danh sách và **Tạo dự án**. Không thêm dãy thẻ thống kê CPU, số file hoặc số lần dựng lên đầu trang.

- Thẻ rộng tối thiểu 244 px khi đủ chỗ. Ảnh tỷ lệ 4:3, cùng nền trung tính, vật nằm trọn khung. Dưới ảnh là tên dự án, loại và thời điểm sửa. Nêu lỗi hoặc tác vụ đang chạy nếu có. Menu quản lý chỉ gồm thao tác phụ.
- Khi chưa có dự án, hiển thị hướng dẫn ngắn cùng bốn lựa chọn tạo mới. Khi tìm kiếm rỗng, giữ từ khóa và nút “Xóa bộ lọc”. Không hiển thị dự án giả.
- Ở dạng danh sách, dùng bảng có viền ngoài, hàng 44–52 px, đầu cột cố định khi cuộn. Tên căn trái, kích thước tệp căn phải. Tên dài có thể xem đầy đủ bằng bàn phím.

### Tạo dự án

Dùng lưới 2 × 2 trên desktop, một cột trên điện thoại. Mỗi lựa chọn có một hình minh họa nguyên bản hoặc ảnh render cục bộ, tên loại, ví dụ, dữ liệu tối thiểu và điều người dùng sẽ chỉnh. Cùng khung ảnh, góc nhìn 3/4 và hướng chiếu sáng cho cả bốn loại.

| Lựa chọn | Mẫu gợi ý | Dòng mô tả trên thẻ |
|---|---|---|
| Đồ vật | Bình gốm có quai | Tạo khối từ đường viền hoặc quét vật từ nhiều góc. |
| Sản phẩm | Chai có nhãn | Dựng đúng kích thước, thay nhãn và tạo biến thể. |
| Linh kiện điện tử | Bo mạch và hàng chân | Căn mặt bo, đặt lỗ và điểm nối dây. |
| Nhân vật | Vận động viên nguyên bản | Điều chỉnh vóc dáng, trang phục và chuyển động. |

Sau khi chọn loại, gợi ý phương pháp kèm lý do và giới hạn. Cho quay lại mà vẫn giữ tên, tệp đã chọn và thao tác đã nhập. Bước nhập có vùng thả nhiều tệp và nút “Chọn ảnh”. Mỗi hàng ảnh cho chọn mặt, vai trò, xoay, thay hoặc gỡ. Hiện lỗi đúng tệp và cho thử lại từng tệp.

## 5. Studio trên màn hình laptop

Mốc thiết kế **1366 × 768 px**. Thanh đầu 52 px và thanh trạng thái 32 px để lại 684 px cho vùng làm việc. Bảng trái 228 px, bảng phải 300 px, cột giữa còn khoảng 838 px tính cả đường chia. Đặt đường chia trong kích thước từng bảng. Thanh chế độ ở cột giữa cao 40 px. Khi chưa mở timeline, khung xem còn khoảng 838 × 644 px.

| Khu vực | Thành phần từ đầu đến cuối | Hành vi |
|---|---|---|
| Thanh đầu | Quay lại dự án, tên, đã lưu, hoàn tác/làm lại, hành động chính | Ưu tiên giữ hành động chính và trạng thái lưu khi hẹp |
| Trái | Nguồn, Cấu trúc, Phiên bản | Chỉ một tab mở, có tìm nhanh và bộ phận đang chọn |
| Giữa | Ảnh, Mô hình, Chia đôi, Đối chiếu | Vật thể chiếm khoảng 70–80% cạnh giới hạn khi vừa khung |
| Phải | Tên phần đang chọn, thuộc tính, nâng cao, đặt lại | Theo ngữ cảnh, cuộn riêng, không đẩy canvas xuống |
| Dưới | Chế độ CPU, đơn vị, kích thước hoặc tọa độ, trạng thái tác vụ | Nhấp trạng thái để xem chi tiết, không hiện % giả |

**Một hành động chính tại một thời điểm.** Khi thiếu dữ liệu bắt buộc, hướng người dùng tới “Bổ sung ảnh” hoặc “Chọn mẫu”. Khi đủ dữ liệu, dùng “Dựng thử”. Khi chỉnh tham số, dùng “Cập nhật mô hình”. Khi có bản dựng hợp lệ, dùng “Kiểm tra” rồi “Xuất GLB”. Đưa các định dạng khác vào bảng xuất. Không để hai nút màu teal cùng tranh sự chú ý trong một vùng.

### Hành vi vùng xem

- Góc trên trái có tên góc nhìn. Đặt cụm camera, vừa khung, zoom ở mép ngoài vùng thao tác. Không che điểm chọn khi người dùng kéo sát mép. Cho thu gọn cụm công cụ.
- Trong chế độ ảnh, kéo bằng công cụ hiện hành, giữ Space và kéo để di chuyển. Trong chế độ mô hình, kéo để xoay, Shift và kéo để di chuyển. Có nút thay thế cho mọi thao tác. Esc hủy thao tác đang làm trước khi đóng panel.
- Chia đôi có thanh kéo tỷ lệ, nhãn rõ “Ảnh gốc” và “Mô hình”. Khóa camera khi đối chiếu cùng hướng. Không ép đồng bộ góc khi ảnh không có camera tương ứng. Cảnh báo khi so sánh sai góc.
- Lựa chọn trong cây bộ phận, đường bao trên canvas và tiêu đề bảng phải phải luôn khớp. Tắt hiển thị một phần không làm mất lựa chọn hoặc dữ liệu. Cho khóa để tránh kéo nhầm.

## 6. Bốn chế độ chuyên biệt

Giữ thanh đầu, vị trí lệnh, bố cục và cách lưu giống nhau. Thay bộ công cụ, nội dung thuộc tính và hướng dẫn phù hợp tác vụ.

### Đồ vật

Bảng trái liệt kê vùng ngoài, lỗ, đảo và mặt sau. Vùng giữa cho xem đường gốc và đường đã làm gọn. Phân biệt bằng nét liền, nét đứt và nhãn. Bảng phải có Đùn khối, Xoay biên dạng hoặc Quét nhiều góc. Chỉ hiện nhóm thông số của phương pháp đang chọn. Khi đường bao tự cắt, đưa camera tới đúng điểm lỗi và cho hoàn tác.

### Sản phẩm

Dùng cây thân, nắp, nhãn và phụ kiện. Trong chế độ dán nhãn, đặt artwork phẳng cạnh chai, cho kéo góc bắt đầu và hiển thị đường nối. Hiện góc phủ cùng đơn vị độ. Dải biến thể hiển thị thumbnail cùng góc chụp. Chỉnh một SKU phải cho biết đang thay đổi nhãn riêng hay hình học dùng chung.

### Linh kiện điện tử

Đặt công tắc Mặt trên / Mặt dưới sát tên góc nhìn. Có nút hiện gốc, trục và số chân. Dùng dấu bất đối xứng để kiểm tra hướng khi lật bo. Bảng chân gồm STT, tên, X, Y, Z, tình trạng xác nhận. Khi bảng phải hẹp, mở bảng chân ở ngăn dưới có thể kéo cao. Chọn một hàng sẽ làm nổi đúng đầu tiếp xúc trên mô hình. Chỉ hiện nhãn chân khi chọn hoặc khi bật lớp nhãn.

### Nhân vật

Bảng trái có Mẫu, Cơ thể, Tóc, Trang phục, Xương và Chuyển động. Bảng phải có thanh trượt đi kèm số và nút đặt lại từng nhóm. Đặt nút bật xương, mốc và vùng xuyên trang phục sát vùng xem. Mở timeline cao 112 px phía dưới cột giữa khi chọn clip, có phát, tạm dừng, thời gian, tốc độ và lặp. Cho thu gọn để chỉnh khuôn mặt. Dùng ký hiệu trái/phải theo nhân vật. Điểm chưa chắc chắn có nét đứt và thao tác sửa tay.

## 7. Ví dụ triển khai xuyên suốt

Dùng dự án thử **Bo điều khiển 16 chân** để kiểm tra tính liên tục của giao diện.

1. Từ thư viện chọn Linh kiện điện tử. Nhập ảnh hai mặt và nắn theo bốn góc. Bảng phải hiển thị các số đo 50 × 30 × 1,6 mm do người dùng nhập.
2. Chọn hàng A trong cây. Bảng phải đổi sang “Hàng A”, bên dưới là số chân 8, bước 2,54 mm và nhịp đầu cuối 17,78 mm. Vùng xem chỉ đánh số hàng A. Thanh đầu hiện “Cập nhật mô hình”.
3. Sau khi dựng, giữ camera tại góc vừa xem. Chọn chân A4 trong bảng, thấy điểm tương ứng trên bo. Tên tín hiệu còn thiếu được ghi “Chưa xác nhận”. Không tự điền chức năng điện.
4. Mở Đối chiếu và chọn lỗ lệch tâm. Nếu chưa có đoạn đo độc lập, hiển thị “Chưa có số đo đối chứng” cùng nút “Thêm số đo”. Không hiện phần trăm giống nhau.
5. Mở Xuất, cho xem danh sách GLB, pins.json và báo cáo. Nếu chỉnh bước chân sau khi dựng, đổi trạng thái thành “Bản dựng cũ” và cho dựng lại hoặc xuất rõ phiên bản cũ.

## 8. Trạng thái tương tác và phản hồi

| Trạng thái | Phản hồi giao diện | Cách tiếp tục |
|---|---|---|
| Chưa có ảnh | Mô tả cách chụp đúng loại | Chọn ảnh hoặc chọn mẫu |
| Thiếu kích thước | “Đang dùng tỷ lệ tương đối” | Thêm đoạn đo hoặc dựng thử |
| Đang dựng | Giữ hình gần nhất, hiện bước thật và dấu “Bản trước” | Hủy hoặc xem tác vụ |
| Chưa biết thời lượng | Tên bước cùng số ảnh đã xử lý nếu có | Không hiển thị ETA hoặc % giả |
| Đang lưu / Đã lưu | Nhãn nhẹ cạnh tên dự án | Không bật hộp thoại mỗi lần lưu |
| Lưu thất bại | Giữ thay đổi, báo trực tiếp tại trạng thái lưu | Thử lại hoặc lưu bản riêng |
| Mất WebGL | “Đã chuyển sang chế độ xem CPU” | Giữ camera và bộ phận đang chọn |
| Thiếu công cụ ngoài | Tên gói và chức năng bị ảnh hưởng | Mở Gói cài hoặc dùng cách thủ công |
| Lỗi hình học | Nêu đúng cạnh, vùng hoặc bộ phận | Đưa tới vị trí và mở công cụ sửa |
| Lỗi xuất | Nêu nguyên nhân, giữ bản xuất tốt gần nhất | Xem lỗi hoặc thử lại |
| Xóa dự án | Tên dự án, phạm vi, dung lượng và bản sao ngoài ứng dụng | Nút “Giữ lại” và “Xóa dự án” tách biệt |

Hiện lỗi trường ngay dưới trường tương ứng. Dùng thông báo ngắn tự ẩn cho thao tác đã hoàn thành và có thể lặp lại. Lỗi chặn phải tồn tại đến khi được xử lý hoặc đóng chủ động. Hộp thoại chỉ dùng cho quyết định cần tập trung, thao tác xóa hoặc xung đột dữ liệu. Khi đóng, trả focus về điểm đã mở.

## 9. Đối chiếu và xuất

- Bố trí ảnh gốc và bản dựng cùng tỷ lệ. Có thanh chỉnh độ trong suốt, lớp đường biên và vùng khác biệt. Luôn thấy nhãn “Ảnh dùng để dựng” hoặc “Ảnh đối chứng độc lập”.
- Bảng đo có Tên, Chuẩn, Kết quả, Sai lệch, Đơn vị và Kết luận. Hiện theo nhóm kích thước, bề mặt và cấu trúc. Mỗi dòng có thể đưa camera tới đúng vị trí. Không gộp điểm chung đánh lừa người dùng.
- Trong hộp xuất, chọn mục đích Web, Game, In 3D hoặc CAD trước khi chọn định dạng. Gợi ý GLB cho Web và Game. Với định dạng không tương thích, hiển thị lý do ngay bên cạnh.
- Nêu rõ lớp sẽ mất, kích thước ước tính, file kèm theo và ảnh có chứa thông tin cá nhân nếu có. Sau khi kiểm tra và ghi tệp thành công mới hiện nút tải. Giữ liên kết tới báo cáo và phiên bản.

## 10. Responsive, bàn phím và hiệu năng

| Chiều rộng | Cách bố trí |
|---|---|
| Từ 1440 px | Có thể tăng trái lên 256 px, phải 320 px, phần còn lại ưu tiên canvas |
| 1100–1439 px | Ba cột, cho thu gọn hai bảng. Nếu vùng giữa nhỏ hơn 560 px, tự thu bảng ít dùng hơn |
| 760–1099 px | Mở một bảng mỗi lần. Chế độ chia đôi chuyển xếp dọc nếu ảnh quá nhỏ |
| Dưới 760 px | Một cột theo bước, bảng trượt phía dưới, nút chính dễ chạm, không phụ thuộc hover |

- Khi chiều cao dưới 700 px, thu gọn timeline và nhóm nâng cao trước. Không ép toàn trang Studio cuộn ngang. Bảng số liệu rộng có vùng cuộn riêng và cột tên cố định.
- Tab theo thứ tự đọc, Enter kích hoạt, phím mũi tên chỉnh từng nấc, Ctrl/Cmd + Z hoàn tác và Ctrl/Cmd + Shift + Z làm lại. Phím F vừa khung khi vùng xem có focus. Không chiếm phím lúc nhập chữ hoặc dùng bộ gõ tiếng Việt.
- Cho nhập số thay kéo. Chấp nhận dấu phẩy hoặc dấu chấm thập phân hợp lệ, không tự sửa khi người dùng đang gõ dở. Phân biệt 0 và chưa có giá trị.
- Khi tắt WebGL, vẫn chọn được bộ phận, đổi góc theo bước, zoom, so sánh, xem khung animation và xuất. Trong lúc chờ ảnh CPU, giữ khung cũ kèm nhãn đang cập nhật. Gộp thao tác kéo, chỉ nhận kết quả mới nhất.
- Chuyển màu trong 100–150 ms, mở bảng trong 160–200 ms. Tôn trọng tùy chọn giảm chuyển động. Không tự xoay vật, phát clip nền hoặc duy trì vòng render khi cảnh đứng yên. Chỉ nạp thumbnail trong vùng nhìn thấy.

## 11. Danh sách nghiệm thu giao diện cho Agent

Trước khi hoàn tất, ghi ảnh chụp thật và kết quả thao tác vào báo cáo của dự án. Dùng fixture không chứa dữ liệu riêng tư. Các mục sau hiện là yêu cầu thiết kế, chưa được kiểm thử trên phần mềm.

- [ ] Ở 1366 × 768, thấy trọn tên hành động chính, lựa chọn hiện tại, đơn vị và vùng xem. Không có khoảng trắng lớn do panel bị ép cùng chiều cao.
- [ ] Kiểm tra thêm 1440 × 900, 1024 × 768 và 390 × 844. Không mất thao tác khi đổi kích thước hoặc zoom trình duyệt tới 200%.
- [ ] Có ảnh chụp thư viện rỗng, thư viện có dự án, tạo mới, nhập nhiều ảnh, bốn Studio, đối chiếu, xuất, tác vụ, cài đặt và ít nhất một lỗi có thể phục hồi.
- [ ] Tất cả trạng thái nút, focus, chữ tiếng Việt có dấu, nhãn dài, bảng số liệu và độ tương phản đã được kiểm tra. Không chỉ dùng màu để truyền trạng thái.
- [ ] Từ bàn phím có thể tạo dự án, nhập thông số, dựng, đổi góc, kiểm tra và xuất mà không kẹt focus.
- [ ] Khi thay tham số liên tục, kết quả cũ không đè bản mới. Khi hủy hoặc lỗi, giữ nguyên dữ liệu người dùng.
- [ ] Với mạng ngoài bị chặn và WebGL tắt, không thiếu font, hình minh họa hoặc điều khiển. Cả bốn quy trình vẫn tạo được bản xem và tệp thật trên CPU.
- [ ] Thực hiện đầy đủ ví dụ bo 16 chân, kiểm tra ánh xạ A4 và sự khác biệt giữa số đo đã nhập với số đo đối chứng.

**Tiêu chí cuối cùng.** Người dùng mở một dự án bất kỳ phải trả lời được ba câu ngay trên màn hình. Mình đang chỉnh phần nào? Những thông tin nào còn thiếu? Bước tiếp theo là gì?
