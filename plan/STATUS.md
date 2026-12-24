# Trạng thái dự án

**Hiện tại:** đã dựng khối vòng đệm có lỗ từ ảnh vẽ được bằng CPU từ mọi góc và xuất GLB, mới gọi được từ test. Giao diện và API chỉ có trang trạng thái kết nối. Chưa chạy ca nghiệm thu nào.
**Việc kế tiếp:** M1.7

Trạng thái công việc dùng một trong năm giá trị: chưa làm, đang làm, bị chặn, chờ kiểm tra, đạt. Kết luận của từng ca kiểm thử theo quy ước riêng trong [ma trận nghiệm thu](../docs/05-ACCEPTANCE.md).

## Lát việc của M1

Mỗi lát là một thay đổi nhỏ có test. Làm từ trên xuống. Mã viết ở bước 01 nằm ngay tại vị trí thật trong `server/`, không viết bản thử rồi bỏ.

| Lát | Kết quả | Xong khi | Trạng thái |
|---|---|---|---|
| M1.1 | Khung repo: git, `.gitignore`, uv, pnpm, lệnh chung, `import-linter` | `pnpm check` xanh; một import sai ranh giới làm nó đỏ | Đạt |
| M1.2 | Script sinh ảnh vòng 40 mm, lỗ 12 mm lệch 4 mm, có dấu màu; số đo chuẩn để riêng | Chạy hai lần cho cùng hash | Đạt |
| M1.3 | Đơn vị và hệ trục trong `geometry/` | Bốn điểm chuẩn đi rồi về đúng, kể cả có node cha | Đạt |
| M1.4 | Mask → contour có lỗ → mesh đùn | Lỗ thông, khối kín, đổi 3 sang 6 mm chỉ đổi trục dày | Đạt |
| M1.5 | Rasterizer CPU có z-buffer | Bốn góc nhìn đúng hướng dấu màu, có số đo thời gian | Đạt |
| M1.6 | Ghi GLB và đọc lại độc lập | glTF Validator không có lỗi, kích thước đúng theo mét | Đạt |
| M1.7 | Thử sớm scan, CAD, rig, video, offline | Bốn câu hỏi ở [quyết định 0001](../docs/decisions/0001-cau-truc-va-stack.md) có câu trả lời, phiên bản được khóa | Chưa làm |
| M1.8 | SQLite, di trú, kho tệp, API dự án | Tạo, tìm, nhân bản, xóa qua API; di trú lỗi thì chỉ đọc | Chưa làm |
| M1.9 | Nhập ảnh, bản nháp, phiên bản | DATA-01 | Chưa làm |
| M1.10 | Worker nặng, SSE, hủy, chống trùng | DATA-02 | Chưa làm |
| M1.11 | Phục hồi sau khi tắt đột ngột | DATA-03 | Chưa làm |
| M1.12 | Worker tương tác và API xem thử | DATA-04 | Chưa làm |
| M1.13 | Web: biến CSS theo [thiết kế UI](../docs/07-UI_UX_DESIGNE.md), thư viện dự án, chọn loại, nhập ảnh | Tạo dự án, nhập nhiều ảnh, tải lại trang vẫn còn | Chưa làm |
| M1.14 | Web: mask, contour, đo, undo, tự lưu | UX-01 | Chưa làm |
| M1.15 | Web: dựng, xem CPU, xuất, mở lại | CORE-02; luồng vòng đệm qua Playwright khi tắt WebGL và chặn mạng | Chưa làm |

Khi M1 đạt, chia 04 thành các lát cùng dạng này. Không chia trước các mốc sau vì kết quả M1 sẽ làm chúng thay đổi.

## Tổng quan theo kế hoạch

| Mã | Phạm vi | Trạng thái | Bằng chứng cần có |
|---|---|---|---|
| 01 | Khả thi | Đang làm | M1.1–M1.7 |
| 02 | Nền tảng | Chưa làm | M1.8–M1.12 |
| 03 | Studio | Chưa làm | M1.13–M1.15, UX-02 |
| 04 | Đồ vật | Chưa làm | O1–O4; O5 làm cùng 08 |
| 05 | Sản phẩm | Chưa làm | P1–P4 |
| 06 | Điện tử | Chưa làm | E1–E6 |
| 07 | Nhân vật | Chưa làm | C1–C5 |
| 08 | Quét | Chưa làm | O5, MV1–MV3 |
| 09 | Gói nâng cao | Chưa làm | CAD, rig và video |
| 10 | Kiểm định và xuất | Chưa làm | Báo cáo số đo, tệp đọc lại |
| 11 | Kiểm thử hệ thống | Chưa làm | Ma trận và hiệu năng |
| 12 | Bàn giao | Chưa làm | Diễn tập máy sạch |

## Nhật ký

Ghi mới nhất lên đầu. Mỗi mục gồm ngày, lát việc, thay đổi, lệnh và kết quả, vấn đề còn mở. Không xóa lần thất bại.

**2026-12-24 • M1.6 đạt.** `exchange/glb.py` ghi GLB tự chứa bằng pygltflib; `quality/glb_readback.py` đọc lại bằng Trimesh và so với mô hình trước khi cho công bố. `Material` chuyển sang `geometry/material.py` để vẽ và xuất dùng chung.

- glTF Validator 2.0.0-dev.3.10: 0 lỗi, 0 cảnh báo, một ghi chú `IMAGE_NPOT_DIMENSIONS` (ảnh 800 × 800, hợp lệ trong glTF 2.0).
- Trimesh đọc lại: 0,040 × 0,003 × 0,040 m, đổi dày 6 mm thành 0,006 m; khối kín sau khi gộp đỉnh; dấu màu đúng chỗ khi tra UV.
- Bên đọc từ chối tệp sai kích thước, lật trục, thiếu tam giác, thiếu ảnh, hỏng hoặc trỏ ra tệp ngoài.
- `pnpm check` xanh, 63 test server và 2 test web; `pnpm test:integration` xanh, 1 test.
- Chưa làm: skin, morph, clip (M1.7 và 07). GLB không ghi pháp tuyến nên mặt cong nhìn theo từng phẳng nhỏ.

**2026-12-24 • M1.5 đạt.** `render/camera.py` và `render/raster.py`: chiếu trực giao, z-buffer, bộ đệm ID tam giác, màu mặt trước lấy từ ảnh qua UV, chế độ màu phẳng và có sáng. `Mesh` có thêm nhóm mặt trước, sau, bên.

- Bốn góc trước, sau, xiên, cạnh: đúng vị trí dấu màu và lỗ trong 0,1 mm; đã xem ảnh bằng mắt.
- Thời gian trung vị, chỉ NumPy, máy 8 luồng logic, 11,7 GB RAM. Vòng đệm: 21–73 ms ở 256 px, 45–251 ms ở 512 px, 144–909 ms ở 1024 px. Khối cầu ở 512 px: 185 ms với 20 nghìn tam giác, 598 ms với 201 nghìn. Đỉnh bộ nhớ NumPy 29 MB ở 512 px.
- Kết luận: chưa cần Numba. Vẽ 256 px khi kéo, 512 px khi dừng.
- `pnpm check` xanh, 53 test server và 2 test web.
- Chưa làm: chiếu phối cảnh, cắt mặt gần, khử răng cưa, morph và skin.
- Còn mở: thành bên có sọc sáng tối vì đường viền dò từ mask còn gợn bậc thang. Làm mượt viền ở kế hoạch 04.

**2026-12-24 • M1.4 đạt.** Ảnh → mask (Otsu) → đường viền → khối đùn: `vision/mask.py`, `vision/contour.py`, `geometry/region.py`, `geometry/extrude.py`. Thêm OpenCV, Shapely và danh mục `contracts/errors.py`.

- Vòng đệm: lỗ đo 12,00 mm, tâm (4,00; 0,00), đường kính lỗ tính theo diện tích 11,994 mm. Khối kín, đặc trưng Euler bằng 0. 2416 tam giác, khoảng 0,3 giây. `pnpm check` xanh, 40 test server và 2 test web.
- `findContours` đi qua tâm pixel nên hụt nửa pixel mỗi phía; đã bù khi dò viền.
- Lỗi tìm thấy khi làm: nét dày 1 pixel từng thành tam giác sai mà không báo. Nay so diện tích với số pixel và báo `REGION_TOO_THIN`.
- Lỗi thứ hai: earcut làm khối hở khi các lỗ thẳng hàng, như hàng chân PCB. Đã thay bằng Delaunay có ràng buộc, xem quyết định 0001.
- 300 ảnh hình ngẫu nhiên: 284 ảnh dò đúng số vùng, sai số tổng diện tích tối đa 1,5%; 16 ảnh bị từ chối.
- Chưa làm: UV và màu mặt trước (cần cho M1.5), chọn vùng cần giữ, bo cạnh.

**2026-12-24 • M1.3 đạt.** `reform/geometry/axes.py` đổi điểm, hướng và ma trận node giữa hệ mô hình (mm, Z lên) và glTF (m, Y lên). `geometry` đã được bỏ ngoặc trong `importlinter`.

- Test: bốn điểm chuẩn đi rồi về, điểm (10, 20, 3) mm thành (0,010; 0,003; −0,020) m, không lật tay, hai node cha-con có xoay, dịch, co giãn ghép ra cùng kết quả ở hai hệ.
- Rà lại M1.2 và M1.3 bằng 14 lỗi cố ý: 3 lỗi lọt test (giá trị trong JSON, ảnh lệch nửa pixel), đã bổ sung test. Hướng có độ dài 0 trước đây cho NaN, nay báo `ValueError`.
- `pnpm check` xanh, 13 test server và 2 test web.
- Phép đổi từ pixel ảnh sang mm (đảo chiều v) làm cùng M1.4.

**2026-12-24 • M1.2 đạt.** `fixtures/make_washer.py` ghi `input/` (ảnh 800 × 800, 16 px/mm, `params.json`) và `truth/measurements.json`. Thêm NumPy 2.5.5 và Pillow 13.0.0.

- Chạy script ở hai tiến trình riêng cho cùng SHA-256 cả ba tệp (`washer.png` bắt đầu bằng `24015663`).
- Test đo lại từ ảnh: đường kính ngoài 40 ± 0,2 mm, lỗ 12 ± 0,1 mm tại (4, 0), dấu màu tại (0, 13); thông số đầu vào không chứa số đo đối chứng.
- `pnpm check` xanh, 5 test server và 2 test web.
- Hash chỉ được bảo đảm trên cùng phiên bản Pillow đã khóa.

**2026-12-24 • M1.1 đạt.** Chủ dự án duyệt quyết định 0001. Dựng khung repo.

- `pnpm check`: 8 nhóm kiểm tra xanh, khoảng 22 giây; 2 test server, 2 test web.
- Năm vi phạm cố ý đều làm kiểm tra đỏ: `contracts` import `api`, `api` import `numpy`, `api` chạm `numpy` qua `geometry`, mô-đun chưa khai báo, kiểu TypeScript cũ hơn OpenAPI.
- `pnpm dev`: mở bằng Chromium thấy "Đã kết nối. Phiên bản 0.1.0."; cả hai cổng chỉ nghe trên 127.0.0.1.
- Đã gặp: tên hợp đồng tiếng Việt làm `lint-imports` hỏng trên console cp1252, nên đổi sang tiếng Anh. Cổng 5173 trùng dự án khác, nên dùng 5273 và 8273.
- Còn mở: dừng `pnpm dev` bằng cách giết tiến trình ngoài cùng để lại uvicorn mồ côi trên Windows. Chưa thử Ctrl+C. Xử lý triệt để bằng Job Object ở M1.10–M1.11.

**2026-12-24 • Tài liệu.** Thêm CLAUDE.md, yêu cầu, quy ước code và quyết định 0001. Viết lại kiến trúc và hợp đồng. Đọc metadata thư viện trên PyPI và npm; chưa cài gói nào.
