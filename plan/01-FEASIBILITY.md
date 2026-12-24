# 01 • Kiểm chứng trước khi khóa công nghệ

**Đầu vào** là workspace, môi trường CPU, một ảnh vòng đệm tự tạo có lỗ lệch tâm, một ảnh chụp đối chứng và các thông số đo riêng. **Đầu ra** là báo cáo khả thi cùng quyết định công nghệ có thể lặp lại trên máy sạch.

Điểm xuất phát là stack đề xuất trong [quyết định 0001](../docs/decisions/0001-cau-truc-va-stack.md). Kết quả của bước này là chốt hoặc sửa quyết định đó.

## 01.1 • Lập hồ sơ môi trường

- Ghi OS, kiến trúc, số lõi, RAM khả dụng, thư mục tạm, quyền ghi, dung lượng, trình duyệt. Không thu số serial hoặc thông tin định danh.
- Chọn một bộ phiên bản Python, Node và thư viện có gói cài CPU tương thích Windows. Chạy thử nhập thư viện trong môi trường mới. Tách riêng CAD, Blender, MediaPipe và MVS nếu ràng buộc phiên bản xung đột. Ghi bản chính xác sau thử nghiệm.
- Thiết kế phép dò tính năng bằng thao tác nhỏ có kết quả. Thấy executable trong PATH chưa chứng minh chạy được. Không tự tải gói trong khi người dùng mở dự án.

## 01.2 • Thử nghiệm cắt ngang

1. Tạo ảnh thử tương phản với đường kính ngoài 40 mm, lỗ 12 mm lệch tâm 4 mm, dấu màu ở một phía. Cất số đo kiểm định tách khỏi thông số cấp cho thuật toán. Đặt dày 3 mm do người dùng nhập.
2. Trích hai biên, phân bố đỉnh theo đường cong, tam giác hóa có lỗ, sinh thân và thành trong. Chiếu từ trên để kiểm tra lỗ còn mở. Đổi dày thành 6 mm, xác nhận chỉ trục dày thay đổi.
3. Vẽ trên CPU ở góc trước, sau, xiên và cạnh. Tắt WebGL và tăng tốc phần cứng trong trình duyệt thử. Kiểm tra ảnh xiên khác mặt trước, mặt gần che mặt xa, dấu màu đúng hướng. Không dùng ảnh đầu vào thay ảnh mô hình.
4. Xuất GLB, mở bằng bộ đọc khác. Đo lại hộp bao với đơn vị mét, kiểm tra mặt đảo, đỉnh không hữu hạn, file ngoài. Ghi thời gian lần đầu và lần lặp.

## 01.3 • Thử sớm các rủi ro khó

| Nhánh | Phép thử nhỏ | Hướng xử lý nếu lỗi |
|---|---|---|
| Scan | Ghép một nhóm ảnh có họa tiết bằng CPU, chạy một bước dày trên CPU | Tách môi trường hoặc chọn thuật toán CPU khác, ghi phần chưa chứng minh |
| CAD | Tạo solid có lỗ, xuất STEP, đọc lại số solid và kích thước | Cách ly OpenCascade, giữ nhánh mesh độc lập |
| Rig | Gấp một khuỷu có trọng số rồi xuất và đọc lại skin | Chọn bộ ghi glTF bảo toàn skin, không chuyển qua mesh tĩnh |
| Video | Giải mã clip ngắn và đọc mốc theo thời gian trên CPU | Dùng bộ suy luận CPU khác hoặc cài gói mốc riêng |
| Offline | Chặn toàn bộ mạng ngoài loopback và xóa cache trình duyệt | Đưa font, WASM, trọng số và worker vào gói cục bộ |

## Nghiệm thu

Ghi rõ nhánh đã chạy, nhánh chưa chạy và lý do, quyết định phiên bản, chi phí cài, giấy phép và số đo. Chỉ khóa lõi sau khi vòng đệm vượt qua luồng CPU hoàn chỉnh. Nhánh nâng cao chưa đạt vẫn phải theo dõi đến 08–09.
